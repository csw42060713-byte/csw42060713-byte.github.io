"""v1.28.50 — 풋워크 접지 발 미끄러짐 원인 진단(프레임별 귀속).

  python3 test/_diag12848.py before
  python3 test/_diag12848.py after

verify-v12820.py 와 같은 시나리오(diagFwdR/diagFwdL/frontLunge)를 60Hz 로 기록하고,
'양 프레임 모두 밑창 ≤1.8cm' 인 슬라이드 기여를 발별·프레임별로 나눠 보여줍니다.
"""
import json
import math
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
import verify_v12818_lib as L

EXT_JS = r"""
window.__SNAP0 = window.__SNAP;
window.__SNAP = () => {
  const o = window.__SNAP0();
  const S = window.__SR, b = S.body();
  o.px = +S.P.x.toFixed(3); o.pz = +S.P.z.toFixed(3);
  o.spd = +Math.hypot(S.P.vx || 0, S.P.vz || 0).toFixed(2);
  o.recovK = +(b.recovK || 0).toFixed(2);
  o.ikM = +(b.ikMix || 0).toFixed(3);
  o.leadKey = b.ik.leadKey || '';
  o.chSt = b.ik.chSt || '';
  o.phase = +(b.ik.phase || 0).toFixed(2);
  const f = (k) => {
    const q = b.ik[k];
    return {
      x: +q.x.toFixed(4), y: +q.y.toFixed(4), z: +q.z.toFixed(4),
      fx: +q.fx.toFixed(4), fz: +q.fz.toFixed(4), tx: +q.tx.toFixed(4), tz: +q.tz.toFixed(4),
      sw: +q.swing.toFixed(3), lift: +q.lift.toFixed(3), hold: +(q.hold || 1).toFixed(2),
      dur: +q.dur.toFixed(3), ease: q.ease || '', h: +(q.h || 0).toFixed(3),
    };
  };
  o.ikL = f('L'); o.ikR = f('R');
  o.plL = !!b._pinPlantedL; o.plR = !!b._pinPlantedR;
  return o;
};
"""

SCEN = [
    ('diagFwdR', L.JS_DIAG_LUNGE, [-0.70, -0.70]),
    ('diagFwdL', L.JS_DIAG_LUNGE, [0.70, -0.70]),
    ('frontLunge', L.JS_FRONT_LUNGE, None),
]


def analyze(fr, nm, i0=20, i1=60):
    rows = []
    totL = totR = 0.0
    for a, b in zip(fr, fr[1:]):
        if a['i'] < i0 or a['i'] > i1:
            continue
        for key, lo in (('L', 'lowL'), ('R', 'lowR')):
            if a[lo] <= 0.018 and b[lo] <= 0.018:
                d = math.hypot(b['a' + key][0] - a['a' + key][0], b['a' + key][2] - a['a' + key][2])
                if key == 'L':
                    totL += d
                else:
                    totR += d
                if d > 0.0004:  # >0.04cm
                    ik = b['ik' + key]
                    ika = a['ik' + key]
                    rows.append({
                        'i': b['i'], 'key': key, 'cm': round(d * 100, 2),
                        'lowA': round(a[lo] * 100, 2), 'lowB': round(b[lo] * 100, 2),
                        'swB': ik['sw'], 'swA': ika['sw'], 'dur': ik['dur'], 'hold': ik['hold'],
                        'lift': ik['lift'], 'ease': ik['ease'] or '-',
                        'tgt_d': round(math.hypot(ik['tx'] - ika['tx'], ik['tz'] - ika['tz']), 3),
                        'spd': b['spd'], 'ikM': b['ikM'], 'recovK': b['recovK'], 'ph': b.get('ph', ''), 'w': b['w'], 'lg': b['lg'],
                    })
    print('\n== %s ==  L %.1fcm  R %.1fcm  total %.1fcm' % (nm, totL * 100, totR * 100, (totL + totR) * 100))
    # 기여 큰 순
    top = sorted(rows, key=lambda r: -r['cm'])
    for r in top[:22]:
        print('  %4df %s %5.2fcm  low %5.2f→%4.2f  sw %5.2f→%5.2f  dur %.3f hold %.2f lift %.3f %s  spd %.2f ikM %.2f rk %.2f %s'
              % (r['i'], r['key'], r['cm'], r['lowA'], r['lowB'], r['swA'], r['swB'], r['dur'], r['hold'],
                 r['lift'], r['ease'], r['spd'], r['ikM'], r['recovK'], r['ph']))
    # 상위 누적
    for th in (0.01, 0.02, 0.03):
        s = sum(r['cm'] for r in rows if r['cm'] >= th)
        print('   >= %.2fcm/프레임: %5.1fcm (n=%d)' % (th, s, sum(1 for r in rows if r['cm'] >= th)))
    # 무릎 스냅 상위 프레임
    ks = []
    for aa, bb in zip(fr, fr[1:]):
        d = max(abs(bb['kL'] - aa['kL']), abs(bb['kR'] - aa['kR'])) * 57.2958
        ks.append((round(d, 1), bb['i'], round(bb['kL'], 3), round(bb['kR'], 3), round(bb['ikM'], 2), bb.get('w', 0), round(bb['recovK'], 2)))
    ks.sort(reverse=True)
    print('   knee snap top:', ks[:6])
    return {'L': round(totL * 100, 1), 'R': round(totR * 100, 1), 'top': top[:30], 'knee_top': ks[:6]}


with sync_playwright() as p:
    tag = sys.argv[1] if len(sys.argv) > 1 else 'before'
    br = P.launch(p)
    P.serve(L.PORT)
    pg = P.page(br, 'http://127.0.0.1:%d/?test=1&nc=%s' % (L.PORT, tag))
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.5); }")
    pg.evaluate("() => { " + L.PROBE_JS + " window.__SNAP = " + L.SNAP_JS + "; " + EXT_JS + "; }")
    out = {}
    for nm, js, arg in SCEN:
        fr = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        out[nm] = analyze(fr, nm)
    json.dump({'tag': tag, 'errs': errs, 'scen': out},
              open('/workspace/downloads/v12848-diag-%s.json' % tag, 'w', encoding='utf-8'), ensure_ascii=False)
    print('errs', errs[:4])
    br.close()
