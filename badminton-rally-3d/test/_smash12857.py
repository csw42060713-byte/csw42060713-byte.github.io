# -*- coding: utf-8 -*-
"""v1.28.57 — 스매시 ㄴ자 → 등 뒤 드롭 → 회내 임팩트 → 팔로우스루 진단 시트.
  python3 test/_smash12857.py [tag]
  scratch57/smash-<tag>-q34.png · smash-<tag>-back.png (행 = p, 열 = 프레임)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

OUT = '/workspace/work/scratch57'
os.makedirs(OUT, exist_ok=True)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
PORT = 9457
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=12857d' % PORT

PS = [0.30, 0.33, 0.36, 0.39, 0.42, 0.45, 0.48, 0.51, 0.54, 0.57, 0.60, 0.64]
VIEWS = {
    'q34': "S.camAt(P.x - 2.1, 1.55, P.z + 2.0, P.x, 1.35, P.z + 0.05, 46);",     # 3/4 측면(라켓 쪽 -x 에서)
    'q34r': "S.camAt(P.x + 2.1, 1.55, P.z + 2.0, P.x, 1.35, P.z + 0.05, 46);",    # 반대 3/4
    'back': "S.camAt(P.x - 0.35, 1.75, P.z - 2.9, P.x, 1.30, P.z + 0.2, 50);",   # 3인칭 뒤
    'side': "S.camAt(P.x - 3.0, 1.4, P.z + 0.2, P.x, 1.35, P.z + 0.02, 44);",    # 정측면(-x)
}

rows = {}
with sync_playwright() as p:
    br = P.launch(p)
    errs = []
    pg = P.page(br, BASE, 390, 844, errs, tag='sm')
    pg.evaluate("""() => { const S = window.__SR; S.setTrophy(120); S.start({ view: '3p' }); S.step(0.4);
      document.getElementById('hud').style.opacity = '0'; const m = document.getElementById('menu'); if (m) m.classList.add('hidden');
      document.getElementById('app').classList.remove('menu-on'); S.ui.hint(''); const t = document.getElementById('toast'); if (t) t.classList.remove('show');
      document.getElementById('scene').style.visibility = 'visible'; }""")
    data = []
    for pv in PS:
        r = pg.evaluate("""(pv) => { const S = window.__SR; return S.poseLab({ ready: 0, crouch: 0.2, swing: { type: 'smash', p: pv }, scHold: pv * 0.5 }, 70); }""", pv)
        data.append((pv, r))
        for v, js in VIEWS.items():
            pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
            pg.evaluate("() => window.__SR.render()")
            f = os.path.join(OUT, 'sm-%s-%s-%s.png' % (TAG, v, str(pv).replace('.', '')))
            pg.screenshot(path=f)
            rows.setdefault(v, []).append((pv, f))
    for pv, r in data:
        print(pv, {k: r.get(k) for k in ('hand', 'racketHead', 'elbow', 'shoulder', 'armL', 'torsoY')})
    print('errs', errs[:5])
    br.close()

cell = (190, 300)
for v, items in rows.items():
    sheet = Image.new('RGB', (cell[0] * len(items), cell[1]), (245, 247, 248))
    dr = ImageDraw.Draw(sheet)
    for j, (pv, f) in enumerate(items):
        im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
        sheet.paste(im, (j * cell[0], 0))
        dr.text((j * cell[0] + 5, 4), 'p=%.2f' % pv, fill=(10, 40, 20))
    sp = os.path.join(OUT, 'smash-%s-%s.png' % (TAG, v))
    sheet.save(sp)
    print('saved', sp, sheet.size)
