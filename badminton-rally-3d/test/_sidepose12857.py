# -*- coding: utf-8 -*-
"""v1.28.57 — 사이드 수비 자세(포핸드 -x / 백핸드 +x) poseLab 실측 + 캡처 시트.
  python3 test/_sidepose12857.py [tag]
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
PORT = 9467
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857sp' % PORT

CASES = [('fore', 1), ('back', -1)]
VIEWS = {
    '3p': "S.camAt(R.position.x - 0.45, 1.9, R.position.z - 3.3, R.position.x, 1.0, R.position.z + 0.25, 46);",
    'back': "S.camAt(R.position.x, 1.55, R.position.z - 3.2, R.position.x, 0.85, R.position.z + 0.05, 40);",
    'front': "S.camAt(R.position.x, 1.35, R.position.z + 3.4, R.position.x, 0.8, R.position.z, 40);",
    'q34': "S.camAt(R.position.x - 2.6, 1.5, R.position.z + 2.4, R.position.x, 0.85, R.position.z + 0.05, 40);",
}

rows = {}
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 720, 720, errs, tag='sd')
    for name, d in CASES:
        pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.35);
          document.getElementById('hud').style.opacity = '0'; S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
          document.getElementById('app').classList.remove('menu-on'); const m = document.getElementById('menu'); if (m) m.classList.add('hidden'); document.getElementById('scene').style.visibility = 'visible'; }""")
        r = pg.evaluate("""(d) => { const S = window.__SR;
          const r = S.poseLab({ ready: 1, crouch: 0.2, defend: 1, sideDef: 1, sideDefDir: d }, 150);
          const b = S.body(); const R = b.root; R.updateMatrixWorld(true);
          const v3 = (o) => { const m = o.matrixWorld.elements; return [+(m[12] - R.position.x).toFixed(3), +m[13].toFixed(3), +(m[14] - R.position.z).toFixed(3)]; };
          const sh = v3(b.armL.shoulder), el = v3(b.armL.elbow), hd = v3(b.armL.hand), rh = v3(b.racketHead);
          const sole = (leg, key) => { const pts = b._soleCandidates()[key]; leg.ankle.updateWorldMatrix(true, false); const em = leg.ankle.matrixWorld.elements; let low = 1e9; for (let i = 0; i < pts.length; i += 3) { const y = em[1]*pts[i] + em[5]*pts[i+1] + em[9]*pts[i+2] + em[13]; if (y < low) low = y; } return +low.toFixed(3); };
          return { sd: +(b.sideDef||0).toFixed(2), dir: +(b.sideDefDir||0).toFixed(2),
            torsoY: +b.torso.rotation.y.toFixed(3), pelvisY: +b.hips.rotation.y.toFixed(3), torsoX: +b.torso.rotation.x.toFixed(3), torsoZ: +b.torso.rotation.z.toFixed(3), bodyZ: +b.body.rotation.z.toFixed(3),
            kneeL: +b.legL.knee.rotation.x.toFixed(3), kneeR: +b.legR.knee.rotation.x.toFixed(3),
            hipL: +b.legL.hip.rotation.x.toFixed(3), hipR: +b.legR.hip.rotation.x.toFixed(3),
            sprL: +b.legL.hip.rotation.z.toFixed(3), sprR: +b.legR.hip.rotation.z.toFixed(3),
            ankL: v3(b.legL.ankle), ankR: v3(b.legR.ankle), soleL: sole(b.legL, 'L'), soleR: sole(b.legR, 'R'),
            heelL: +b.heelL.toFixed(2), heelR: +b.heelR.toFixed(2), dbgHipsX: +b.hipsX.toFixed(3), dbgSide: +b.sideDef.toFixed(3), dbgDir: +b.sideDefDir.toFixed(3), dbgPin: +(b._pinDrop||0).toFixed(3), dbgW: +(b.ik.w||0).toFixed(2), dbgBodyZ: +b.body.position.z.toFixed(3),
            sh, el, hd, rh, hipY: +b.hips.position.y.toFixed(3), hipX: +b.hips.position.x.toFixed(3),
            ikL: [+b.ik.L.x.toFixed(2), +b.ik.L.z.toFixed(2)], ikR: [+b.ik.R.x.toFixed(2), +b.ik.R.z.toFixed(2)],
            armX: +b.armL.shoulder.rotation.x.toFixed(2), armZ: +b.armL.shoulder.rotation.z.toFixed(2), armY: +b.armL.shoulder.rotation.y.toFixed(2),
            ex: +b.armL.elbow.rotation.x.toFixed(2), wr: +b.armL.hand.rotation.x.toFixed(2), roll: +b.armL.hand.rotation.z.toFixed(2), yaw: +b.armL.hand.rotation.y.toFixed(2),
            armRx: +b.armR.shoulder.rotation.x.toFixed(2), armRz: +b.armR.shoulder.rotation.z.toFixed(2), armRy: +b.armR.elbow.rotation.x.toFixed(2),
            info: S.info() }; }""", d)
        print(name, json.dumps(r, ensure_ascii=False))
        for v, js in VIEWS.items():
            pg.evaluate("() => { const S = window.__SR; const R = S.body().root; const P = S.state().p; %s }" % js)
            f = os.path.join(OUT, 'sp-%s-%s-%s.png' % (TAG, name, v))
            pg.screenshot(path=f)
            rows.setdefault(v, []).append((name, f))
    print('errs', errs[:5])
    br.close()

for v, items in rows.items():
    sheet = Image.new('RGB', (720 * len(items), 720), (245, 247, 248))
    dr = ImageDraw.Draw(sheet)
    for j, (name, f) in enumerate(items):
        sheet.paste(Image.open(f).convert('RGB'), (j * 720, 0))
        dr.text((j * 720 + 6, 6), name, fill=(10, 40, 20))
    sp = os.path.join(OUT, 'side-%s-%s.png' % (TAG, v))
    sheet.save(sp)
    print('saved', sp)
