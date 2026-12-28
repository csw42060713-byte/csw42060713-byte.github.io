# -*- coding: utf-8 -*-
"""v1.28.57 — 사이드 수비 자세(포핸드 -x / 백핸드 +x) 실측 + 캡처 시트.
  python3 test/_side12857.py [tag]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = '/workspace/work/scratch57'
os.makedirs(OUT, exist_ok=True)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
PORT = 9465
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857s' % PORT

# direc: +1 포핸드(월드 -x 쪽 착지) / -1 백핸드(+x 쪽 착지)
CASES = [('fore', -0.46), ('back', 0.46)]
VIEWS = {
    '3p': None,   # 실제 3인칭 카메라 그대로
    'q34': "S.camAt(P.x - 2.3, 1.45, P.z + 1.9, P.x, 0.95, P.z + 0.15, 46);",
    'front': "S.camAt(P.x, 1.35, P.z + 2.8, P.x, 0.95, P.z, 44);",
    'back': "S.camAt(P.x + 0.2, 1.55, P.z - 2.8, P.x, 0.95, P.z, 50);",
}

rows = {}
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='sd')
    for name, lx in CASES:
        pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.35);
          document.getElementById('hud').style.opacity = '0'; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show'); }""")
        r = pg.evaluate("""(lx) => { const S = window.__SR, G = S.G;
          S.setupRally({ x: lx, y: 2.35, z: -1.05, vx: lx * 1.8, vy: -2.4, vz: -5.2, from: 'ai', shots: 2, px: -0.05, pz: -3.3 });
          G.lastShotType = 'smash'; G.lastShotBy = 'ai';
          let peak = null;
          for (let i = 0; i < 30; i++) { S.tick(1 / 60); const b = S.body(); if (!peak || b.sideDef > peak.sd) peak = { f: i, sd: +(b.sideDef||0).toFixed(2), dir: +(b.sideDefDir||0).toFixed(2) }; }
          const b = S.body(), R = b.root;
          R.updateMatrixWorld(true);
          const v3 = (o) => { const m = o.matrixWorld.elements; return [+(m[12] - R.position.x).toFixed(3), +m[13].toFixed(3), +(m[14] - R.position.z).toFixed(3)]; };
          const sh = v3(b.armL.shoulder), el = v3(b.armL.elbow), hd = v3(b.armL.hand), rh = v3(b.racketHead);
          const kneeL = +b.legL.knee.rotation.x.toFixed(3), kneeR = +b.legR.knee.rotation.x.toFixed(3);
          const hipL = +b.legL.hip.rotation.x.toFixed(3), hipR = +b.legR.hip.rotation.x.toFixed(3);
          const sprL = +b.legL.hip.rotation.z.toFixed(3), sprR = +b.legR.hip.rotation.z.toFixed(3);
          const ankL = v3(b.legL.ankle), ankR = v3(b.legR.ankle);
          const soleL = +b._soleLowL.toFixed(3), soleR = +b._soleLowR.toFixed(3);
          S.render();
          return { peak, sd: +(b.sideDef||0).toFixed(2), dir: +(b.sideDefDir||0).toFixed(2), torsoY: +b.torso.rotation.y.toFixed(3), pelvis: +b.hips.rotation.y.toFixed(3),
            torsoX: +b.torso.rotation.x.toFixed(3), torsoZ: +b.torso.rotation.z.toFixed(3), bodyZ: +b.body.rotation.z.toFixed(3),
            sh, el, hd, rh, kneeL, kneeR, hipL, hipR, sprL, sprR, ankL, ankR, soleL, soleR, hipY: +b.hips.position.y.toFixed(3),
            armX: +b.armL.shoulder.rotation.x.toFixed(2), armZ: +b.armL.shoulder.rotation.z.toFixed(2), armY: +b.armL.shoulder.rotation.y.toFixed(2),
            ex: +b.armL.elbow.rotation.x.toFixed(2), wr: +b.armL.hand.rotation.x.toFixed(2), roll: +b.armL.hand.rotation.z.toFixed(2), yaw: +b.armL.hand.rotation.y.toFixed(2),
            info: S.info(), ik: { L: [+b.ik.L.x.toFixed(2), +b.ik.L.z.toFixed(2)], R: [+b.ik.R.x.toFixed(2), +b.ik.R.z.toFixed(2)], lead: b.ik.leadKey, w: +b.ik.w.toFixed(2) }, hips: b.hips.position.toArray().map(v=>+v.toFixed(2)), root: R.position.toArray().map(v=>+v.toFixed(2)), yaw: +R.rotation.y.toFixed(2), fc: b._fc, step: { L: b.ik.L, R: b.ik.R }, chip: { x: b.hipsX } }; }""", lx)
        print(name, json.dumps(r, ensure_ascii=False))
        for v, js in VIEWS.items():
            if js:
                pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
            else:
                pg.evaluate("() => window.__SR.render()")
            f = os.path.join(OUT, 'side-%s-%s-%s.png' % (TAG, name, v))
            pg.screenshot(path=f)
            rows.setdefault(v, []).append((name, f))
    print('errs', errs[:5])
    br.close()

for v, items in rows.items():
    sheet = Image.new('RGB', (390 * len(items), 844), (245, 247, 248))
    dr = ImageDraw.Draw(sheet)
    for j, (name, f) in enumerate(items):
        sheet.paste(Image.open(f).convert('RGB'), (j * 390, 0))
        dr.text((j * 390 + 6, 6), name, fill=(10, 40, 20))
    sp = os.path.join(OUT, 'side-%s-%s.png' % (TAG, v))
    sheet.save(sp)
    print('saved', sp)
