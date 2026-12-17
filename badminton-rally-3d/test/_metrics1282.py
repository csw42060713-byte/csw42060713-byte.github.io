"""주요 자세 실측 — hipY·무릎·스탠스·발 접지·상체 기울기 (실제 수치 비교용)

  python3 test/_metrics1282.py
"""
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9286
P.serve(PORT)
CASES = {
    'ready': dict(ready=1, crouch=0.12),
    'recv': dict(ready=1, crouch=0.3, recv=1),
    'defend': dict(ready=1, crouch=0.5, defend=1),
    'split': dict(ready=1, crouch=0.2, split=1),
    'lungeL': dict(ready=1, crouch=0.2, lunge=1, lungeSide=-1),
    'serve': dict(ready=1, crouch=0.2, swing=dict(type='serve', p=0.5), scHold=0.5),
    'smash-30': dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.30), scHold=0.30),
    'smash-60': dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.60), scHold=0.60),
    'jump-30': dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=dict(type='jumpSmash', p=0.30), scHold=0.30 * 0.56),
    'jump-62': dict(ready=1, crouch=0.2, jump=0.62, jumpVy=-0.6, swing=dict(type='jumpSmash', p=0.62), scHold=0.62 * 0.56),
    'hairpin-60': dict(ready=1, crouch=0.2, swing=dict(type='hairpin', p=0.60), scHold=0.60),
    'under-60': dict(ready=1, crouch=0.2, swing=dict(type='under', p=0.60), scHold=0.60),
    'crossDrop-60': dict(ready=1, crouch=0.2, swing=dict(type='crossDrop', p=0.60), scHold=0.60),
    'crossHairpin-60': dict(ready=1, crouch=0.2, swing=dict(type='crossHairpin', p=0.60), scHold=0.60),
    'drive-60': dict(ready=1, crouch=0.2, swing=dict(type='drive', p=0.60), scHold=0.60),
}

with sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?test=1&nc=m1282' % PORT, w=390, h=844)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
    out = {}
    for name, st in CASES.items():
        r = pg.evaluate("(o) => window.__SR.poseLab(o, 60)", st)
        out[name] = {k: r[k] for k in ('hipY', 'kneeL', 'kneeR', 'hipL', 'hipR', 'spreadL', 'spreadR',
                                       'stance', 'footY', 'torsoX', 'armL', 'armR', 'racketHead', 'hand', 'shoulder')}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    b.close()
