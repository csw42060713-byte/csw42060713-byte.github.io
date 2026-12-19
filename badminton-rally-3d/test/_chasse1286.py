"""v1.28.6 — 사이드 샤세 실측(조이스틱 1.8초 유지, 60Hz 프레임 샘플).

무릎 굽힘(rad/deg) · 골반 높이 · 발목 최저 높이(코트 관통) · 발 미끄러짐/역전을
프레임별로 기록하고 요약합니다.

  python3 test/_chasse1286.py [--json out.json]
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9296

JS = r"""([dir, secs]) => {
  const S = window.__SR, b = S.body(), th = b.root.position.constructor;
  const out = [];
  S.input.move.x = dir; S.input.move.y = 0;
  // 텔레포트 직후 이전 방향 관성이 섞이지 않게 샤세 방향을 바로 잡습니다.
  b.ik.dirX = -dir; b.ik.dirZ = 0; b.ik.last = ''; b.ik.init = false; b.ik.spdS = 0;
  const n = Math.round(secs * 60);
  for (let i = 0; i < n; i++) {
    S.tick(1 / 60);
    const R = b.root;
    const wp = (o) => { const v = new th(); o.getWorldPosition(v); return [v.x, v.y, v.z]; };
    const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
    out.push({
      i, ph: 'go',
      x: +S.P.x.toFixed(3), z: +S.P.z.toFixed(3),
      spd: +Math.hypot(S.P.vx || 0, S.P.vz || 0).toFixed(2),
      step: S.P.stepKind || '', ph: +(S.P.footPhase || 0).toFixed(2),
      gait: +b.gait.toFixed(2),
      hipY: +b.hips.position.y.toFixed(3),
      hipYc: +(b._hipY || 0).toFixed(3), plant: +(b._plant || 0).toFixed(3),
      hL: +(b.ik.L.h || 0).toFixed(3), hR: +(b.ik.R.h || 0).toFixed(3),
      cap: +(b.ik.cap || 0).toFixed(3),
      bodyY: +b.body.position.y.toFixed(3),
      kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
      hipLx: +b.legL.hip.rotation.x.toFixed(3), hipRx: +b.legR.hip.rotation.x.toFixed(3),
      aL: aL.map(v => +v.toFixed(3)), aR: aR.map(v => +v.toFixed(3)),
      ikL: { x: +b.ik.L.x.toFixed(3), z: +b.ik.L.z.toFixed(3), sw: +b.ik.L.swing.toFixed(2), y: +b.ik.L.y.toFixed(3) },
      ikR: { x: +b.ik.R.x.toFixed(3), z: +b.ik.R.z.toFixed(3), sw: +b.ik.R.swing.toFixed(2), y: +b.ik.R.y.toFixed(3) },
      w: +b.ik.w.toFixed(2),
      sideK: +b.sideK.toFixed(2), dbg: (b.ik.chSt||'-')+'/'+(b.ik.leadKey||'-')+'/'+(b.ik.last||'-'),
      armRz: +b.armR.shoulder.rotation.z.toFixed(2),
      heelL: +b.heelL.toFixed(2), heelR: +b.heelR.toFixed(2),
    });
  }
  S.input.move.x = 0; S.input.move.y = 0;
  for (let j = 0; j < 42; j++) {
    S.tick(1 / 60);
    const R = b.root;
    const wp = (o) => { const v = new th(); o.getWorldPosition(v); return [v.x, v.y, v.z]; };
    const aL = wp(b.legL.ankle), aR = wp(b.legR.ankle);
    out.push({ i: n + j, ph: 'rec', x: +S.P.x.toFixed(3), z: +S.P.z.toFixed(3), spd: +Math.hypot(S.P.vx||0, S.P.vz||0).toFixed(2),
      step: S.P.stepKind || '', ph2: 0, gait: +b.gait.toFixed(2), hipY: +b.hips.position.y.toFixed(3), bodyY: +b.body.position.y.toFixed(3),
      kL: +b.legL.knee.rotation.x.toFixed(3), kR: +b.legR.knee.rotation.x.toFixed(3),
      hipLx: +b.legL.hip.rotation.x.toFixed(3), hipRx: +b.legR.hip.rotation.x.toFixed(3),
      aL: aL.map(v => +v.toFixed(3)), aR: aR.map(v => +v.toFixed(3)),
      ikL: { x: +b.ik.L.x.toFixed(3), z: +b.ik.L.z.toFixed(3), sw: +b.ik.L.swing.toFixed(2), y: +b.ik.L.y.toFixed(3) },
      ikR: { x: +b.ik.R.x.toFixed(3), z: +b.ik.R.z.toFixed(3), sw: +b.ik.R.swing.toFixed(2), y: +b.ik.R.y.toFixed(3) },
      w: +b.ik.w.toFixed(2), sideK: +b.sideK.toFixed(2), armRz: +b.armR.shoulder.rotation.z.toFixed(2),
      heelL: +b.heelL.toFixed(2), heelR: +b.heelR.toFixed(2), dbg: '' });
  }
  return out;
}"""


def summarize(allf):
    if not allf:
        return {}
    frames = [f for f in allf if f.get('ph') != 'rec']
    rec = [f for f in allf if f.get('ph') == 'rec']
    # 최대 보폭(두 발 좌우 간격 최대) 순간
    def gap(f):
        return abs(f['aL'][0] - f['aR'][0])
    mx = max(frames, key=gap)
    # 샤세 구간: side 스텝이거나 가로 이동이 있는 프레임
    side = [f for f in frames if f['step'] == 'side' or abs(f['aL'][0] - f['aR'][0]) > 0.4]
    minK = min(min(f['kL'], f['kR']) for f in frames)
    minKf = min(frames, key=lambda f: min(f['kL'], f['kR']))
    minAnk = min(min(f['aL'][1], f['aR'][1]) for f in frames)
    # 발 미끄러짐: IK에서 심겨 있는(sw==0) 발의 프레임 간 월드 이동 최대
    slide = 0.0
    for a, b in zip(frames, frames[1:]):
        for k, ik in (('aL', 'ikL'), ('aR', 'ikR')):
            if a[ik]['sw'] == 0 and b[ik]['sw'] == 0:
                slide = max(slide, abs(a[k][0] - b[k][0]), abs(a[k][2] - b[k][2]))
    # 발 역전(리드발이 따라발보다 뒤로 가는지): 이동 방향(부호) 기준
    d = 1 if frames[-1]['x'] > frames[0]['x'] else -1
    lead_gap_min = min((f['aL'][0] - f['aR'][0]) * d for f in frames)  # >0이면 리드발이 앞
    return {
        'frames': len(frames),
        'knee_min_rad': round(minK, 3), 'knee_min_deg': round(minK * 57.2958, 1),
        'knee_min_at': minKf['i'],
        'knee_min_pair': [minKf['kL'], minKf['kR']],
        'knee_kL_range': [min(f['kL'] for f in frames), max(f['kL'] for f in frames)],
        'knee_kR_range': [min(f['kR'] for f in frames), max(f['kR'] for f in frames)],
        'max_gap': round(gap(mx), 3), 'max_gap_frame': mx['i'],
        'max_gap_knee': [min(mx['kL'], mx['kR']), max(mx['kL'], mx['kR'])],
        'max_gap_knee_deg': [round(min(mx['kL'], mx['kR']) * 57.2958, 1), round(max(mx['kL'], mx['kR']) * 57.2958, 1)],
        'max_gap_hipY': mx['hipY'], 'max_gap_knees': [mx['kL'], mx['kR']],
        'hipY_range': [min(f['hipY'] for f in frames), max(f['hipY'] for f in frames)],
        'ankle_min': round(minAnk, 3),
        'ankle_below_0.07': sum(1 for f in frames if min(f['aL'][1], f['aR'][1]) < 0.07),
        'ankle_below_0.10': sum(1 for f in frames if min(f['aL'][1], f['aR'][1]) < 0.10),
        'armRz_max': max(f['armRz'] for f in frames),
        'heel_max': [max(f['heelL'] for f in frames), max(f['heelR'] for f in frames)],
        'side_frames': len(side),
        'max_step_x': round(max(f['x'] for f in frames) - min(f['x'] for f in frames), 2),
        'planted_slide_max': round(slide, 4),
        'lead_gap_min': round(lead_gap_min, 3),
        'knee_below_0.5_frames': sum(1 for f in frames if min(f['kL'], f['kR']) < 0.5),
        'knee_below_0.55_frames': sum(1 for f in frames if min(f['kL'], f['kR']) < 0.55),
        'rec_frames': len(rec),
        'rec_knee_min': round(min(min(f['kL'], f['kR']) for f in rec), 3) if rec else None,
        'rec_ank_min': round(min(min(f['aL'][1], f['aR'][1]) for f in rec), 3) if rec else None,
        'rec_ank_below_0.07': sum(1 for f in rec if min(f['aL'][1], f['aR'][1]) < 0.07),
        'rec_hip_max': max(f['hipY'] for f in rec) if rec else None,
    }


def main():
    outj = None
    if '--json' in sys.argv:
        outj = sys.argv[sys.argv.index('--json') + 1]
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=chasse1286' % PORT)
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
        res = {}
        for name, d in (('right', 1), ('left', -1)):
            pg.evaluate("() => { const S = window.__SR; S.pos(0, -1.2); S.step(0.25); }")
            fr = pg.evaluate(JS, [d, 0.95])
            res[name] = fr
            print(name, json.dumps(summarize(fr), ensure_ascii=False))
        print('errors', errs)
        if outj:
            with open(outj, 'w') as f:
                json.dump(res, f)
        b.close()


if __name__ == '__main__':
    main()
