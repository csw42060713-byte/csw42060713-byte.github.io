"""v1.28.20 — 야간 8차 자세·스텝 집중 다듬기 진단(전/후 프레임 덤프).

  python3 test/_diag12820.py before
  python3 test/_diag12820.py after

verify-v12818.py 와 같은 tick 시나리오(60Hz)로 5개 시나리오의 프레임을 기록해
무릎 스냅(°/프레임) · 밑창 최저 높이(lowL/lowR) · 접지 발 미끄러짐을 요약합니다.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import verify_v12818_lib as L


def knee_snap_trace(fr):
    out = []
    for a, b in zip(fr, fr[1:]):
        dL = abs(b['kL'] - a['kL']) * 57.2958
        dR = abs(b['kR'] - a['kR']) * 57.2958
        out.append({'i': b['i'], 'snap': round(max(dL, dR), 2), 'dL': round(dL, 2), 'dR': round(dR, 2)})
    return out


def summarize(fr, nm):
    tr = knee_snap_trace(fr)
    top = sorted(tr, key=lambda r: -r['snap'])[:6]
    both_up = [{'i': f['i'], 'lowL': round(f['lowL'] * 100, 2), 'lowR': round(f['lowR'] * 100, 2)}
               for f in fr if f['lowL'] > 0.005 and f['lowR'] > 0.005]
    print('\n== %s == frames %d' % (nm, len(fr)))
    print(' knee snap top:', top)
    print(' both soles >0.5cm frames(n=%d):' % len(both_up), both_up)
    # 20~90f 상세: snap ≥ 6°/f 또는 양발 1cm↑ 프레임
    det = []
    for t in tr:
        f = fr[t['i']]
        if (t['i'] >= 20 and t['snap'] >= 6.0) or (f['lowL'] > 0.010 and f['lowR'] > 0.010):
            det.append({'i': f['i'], 'snap': t['snap'], 'dL': t['dL'], 'dR': t['dR'],
                        'kL': round(f['kL'], 3), 'kR': round(f['kR'], 3),
                        'lowL': round(f['lowL'] * 100, 2), 'lowR': round(f['lowR'] * 100, 2),
                        'aLy': round(f['aL'][1], 3), 'aRy': round(f['aR'][1], 3),
                        'ankLx': f['ankLx'], 'ankRx': f['ankRx'], 'ikM': f['ikM'], 'w': f['w']})
    print(' notable frames:')
    for d in det:
        print('  ', d)


with sync_playwright() as p:
    tag = sys.argv[1] if len(sys.argv) > 1 else 'before'
    br = P.launch(p)
    P.serve(L.PORT)
    pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=%s' % (L.PORT, tag))
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    pg.evaluate("() => { " + L.PROBE_JS + " window.__SNAP0 = " + L.SNAP_JS + "; window.__SNAP = () => { const o = window.__SNAP0(); const S = window.__SR, b = S.body(); const V = b.root.position.constructor; const hp = (leg) => { const v = new V(); leg.hip.getWorldPosition(v); return [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; }; o.hipL = hp(b.legL); o.hipR = hp(b.legR); const f = (k) => { const q = b.ik[k]; return { x: +q.x.toFixed(3), y: +q.y.toFixed(3), z: +q.z.toFixed(3), sw: +q.swing.toFixed(2), lift: +q.lift.toFixed(3), hold: +(q.hold||1).toFixed(2), dur: +q.dur.toFixed(3) }; }; o.ikL = f('L'); o.ikR = f('R'); o.pqx = +S.P.x.toFixed(3); o.pqz = +S.P.z.toFixed(3); o.spd = +Math.hypot(S.P.vx||0, S.P.vz||0).toFixed(2); o.k_hipY = +(b._hipY||0).toFixed(3); o.k_plant = +(b._plant||0).toFixed(3); o.k_pinDrop = +(b._pinDrop||0).toFixed(3); o.k_ikHipY = +(b.ik.hipY||0).toFixed(3); o.k_hipsY = +b.hips.position.y.toFixed(3); o.k_plL = !!b._pinPlantedL; o.k_plR = !!b._pinPlantedR; return o; }; }")
    res = {}
    res['jumpSmash'] = pg.evaluate(L.JS_JUMP, 18)
    res['scissor'] = pg.evaluate(L.JS_SCISSOR)
    res['frontLunge'] = pg.evaluate(L.JS_FRONT_LUNGE)
    res['diagFwdR'] = pg.evaluate(L.JS_DIAG_LUNGE, [-0.70, -0.70])
    res['diagFwdL'] = pg.evaluate(L.JS_DIAG_LUNGE, [0.70, -0.70])
    json.dump({'tag': tag, 'errs': errs, 'scen': res},
              open('/workspace/downloads/v12820-diag-%s.json' % tag, 'w', encoding='utf-8'))
    print('errs', errs[:4])
    for nm, fr in res.items():
        summarize(fr, nm)
    br.close()
