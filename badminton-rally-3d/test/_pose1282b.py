"""v1.28.2 — 7대 자세 + 크로스 샷 비교 시트 (정면/측면/후면/3·4 뷰)

  python3 test/_pose1282b.py [tag]
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v1282'
PORT = 9297
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=pose1282b' % PORT
OUT = P.ROOT + '/downloads'

VIEWS = {
    'front': "S.camAt(P.x, 1.30, P.z + 3.3, P.x, 1.10, P.z, 42);",
    'side': "S.camAt(P.x + 3.3, 1.35, P.z + 0.1, P.x, 1.10, P.z, 42);",
    'q34': "S.camAt(P.x + 2.6, 1.45, P.z + 2.6, P.x, 1.10, P.z, 44);",
}
CASES = [
    ('ready', dict(ready=1, crouch=0.12)),
    ('defend', dict(ready=1, crouch=0.35, defend=1)),
    ('serve', dict(ready=1, crouch=0.2, swing=dict(type='serve', p=0.5), scHold=0.5)),
    ('jumpSmash-load', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=dict(type='jumpSmash', p=0.30), scHold=0.30 * 0.56)),
    ('jumpSmash-hit', dict(ready=1, crouch=0.2, jump=0.62, jumpVy=-0.6, swing=dict(type='jumpSmash', p=0.62), scHold=0.62 * 0.56)),
    ('hairpin', dict(ready=1, crouch=0.2, swing=dict(type='hairpin', p=0.52), scHold=0.52)),
    ('crossHairpin', dict(ready=1, crouch=0.2, swing=dict(type='crossHairpin', p=0.52), scHold=0.52)),
    ('under', dict(ready=1, crouch=0.2, swing=dict(type='under', p=0.58), scHold=0.58)),
    ('drop', dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.60), scHold=0.60)),
    ('crossDrop', dict(ready=1, crouch=0.2, swing=dict(type='crossDrop', p=0.60), scHold=0.60)),
    ('smash', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.60), scHold=0.60)),
    ('clear', dict(ready=1, crouch=0.2, swing=dict(type='clear', p=0.60), scHold=0.60)),
]

files = []
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 620}, device_scale_factor=1.4,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.getElementById('hud').classList.add('hidden');"
                " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas').forEach(e=>e.style.display='none'); }")
    for name, st in CASES:
        pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st)
        row = []
        for v, js in VIEWS.items():
            pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
            pg.evaluate("() => window.__SR.render()")
            f = os.path.join(OUT, 'p1282-%s-%s.png' % (name, v))
            pg.screenshot(path=f)
            row.append(f)
        files.append((name, row))
    b.close()

cell = (300, 430)
for sheet_i in range(0, len(files), 4):
    part = files[sheet_i:sheet_i + 4]
    sheet = Image.new('RGB', (cell[0] * 3, cell[1] * len(part)), (238, 242, 245))
    dr = ImageDraw.Draw(sheet)
    for i, (name, row) in enumerate(part):
        for j, f in enumerate(row):
            im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
            sheet.paste(im, (j * cell[0], i * cell[1]))
        dr.rectangle([0, i * cell[1], cell[0] * 3, i * cell[1] + 15], fill=(10, 40, 25))
        dr.text((4, i * cell[1] + 2), name, fill=(220, 255, 210))
    f = OUT + '/%s-poses-sheet%d.png' % (tag, sheet_i // 4 + 1)
    sheet.save(f)
    print('saved', f, sheet.size)
