import json, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P
PORT = 9298
P.serve(PORT)
JS = """(o) => { const S = window.__SR; const r = S.poseLab({ ready:1, crouch:0.2, swing:{type:o.type, p:o.p, bh:true}, scHold:o.p*o.dur }, 70);
  const b = S.body(); return { torsoY:r.torsoY, torsoX:r.torsoX, pelvis:r.pelvis,
    sx:+b.armL.shoulder.rotation.x.toFixed(3), sz:+b.armL.shoulder.rotation.z.toFixed(3), ex:+b.armL.elbow.rotation.x.toFixed(3),
    wr:+b.armL.hand.rotation.x.toFixed(3), roll:+b.armL.hand.rotation.z.toFixed(3), byw:+b.armL.hand.rotation.y.toFixed(3),
    rk:r.racketHead, hand:r.hand[0], hipY:r.hipY, kL:r.kneeL, kR:r.kneeR, hL:r.hipL, hR:r.hipR,
    aR:[r.armR.sx, r.armR.sz, r.armR.ex], bodyZ:r.bodyZ, footY:r.footY }; }"""
with sync_playwright() as p:
    b = P.launch(p); pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=bhc' % PORT)
    pg.evaluate("() => { const S=window.__SR; S.start({diff:'mid', view:'3p'}); S.step(0.5); }")
    out = {}
    for shot, dur in (('drop', 0.46), ('smash', 0.5)):
        arr = []
        for k in range(1, 51):
            pv = k / 50 * 0.98
            r = pg.evaluate(JS, {'type': shot, 'p': pv, 'dur': dur})
            r['p'] = round(pv, 3); arr.append(r)
        out[shot] = arr
    b.close()
json.dump(out, open('bh_curve.json', 'w'))
for shot in ('drop', 'smash'):
    print('====', shot)
    arr = out[shot]
    for r in arr:
        if round(r['p']*50) % 2 == 0 or abs(r['p']-0.6)<0.02:
            if any(r[k] is None for k in ('rk','hand','roll','byw','ex','wr')): continue
            print('%4.2f tY %6.2f pv %5.2f ex %6.2f wr %5.2f roll %5.2f byw %5.2f | rk %5.2f %5.2f %5.2f | hip %5.2f k %4.2f/%4.2f aR %5.2f %5.2f' % (
                r['p'], r['torsoY'], r['pelvis'], r['ex'], r['wr'], r['roll'], r['byw'], r['rk'][0], r['rk'][1], r['rk'][2], r['hipY'], r['kL'], r['kR'], r['aR'][0], r['aR'][1]))
