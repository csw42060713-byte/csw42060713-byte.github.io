"""v1.28 현재 자세 시트 — 정면/측면/후면/3/4 뷰를 격자로 저장"""
import json, os, sys
sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9226
P.serve(PORT)
BASE = 'http://127.0.0.1:%d/?test=1&nc=pose' % PORT
OUT = P.ROOT + '/downloads'

VIEWS = {
    'front': "S.camAt(P.x, 1.05, P.z + 3.0, P.x, 0.95, P.z, 42);",
    'side': "S.camAt(P.x + 3.0, 1.15, P.z + 0.1, P.x, 0.95, P.z, 42);",
    'back': "S.camAt(P.x, 1.05, P.z - 3.0, P.x, 0.95, P.z, 42);",
    'q34': "S.camAt(P.x + 2.3, 1.25, P.z + 2.3, P.x, 1.0, P.z, 44);",
}
CASES = [
    ('ready', dict(ready=1, crouch=0.12)),
    ('recv', dict(ready=1, crouch=0.3, recv=1)),
    ('defend', dict(ready=1, crouch=0.5, defend=1)),
    ('split', dict(ready=1, crouch=0.2, split=1)),
    ('lungeL', dict(ready=1, crouch=0.2, lunge=1, lungeSide=-1)),
    ('lungeR', dict(ready=1, crouch=0.2, lunge=1, lungeSide=1)),
    ('clear-30', dict(ready=1, crouch=0.2, swing=dict(type='clear', p=0.30), scHold=0.30)),
    ('clear-60', dict(ready=1, crouch=0.2, swing=dict(type='clear', p=0.60), scHold=0.60)),
    ('smash-30', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.30), scHold=0.30)),
    ('smash-60', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.60), scHold=0.60)),
    ('drop-60', dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.60), scHold=0.60)),
    ('hairpin-60', dict(ready=1, crouch=0.2, swing=dict(type='hairpin', p=0.60), scHold=0.60)),
    ('under-60', dict(ready=1, crouch=0.2, swing=dict(type='under', p=0.60), scHold=0.60)),
    ('drive-60', dict(ready=1, crouch=0.2, swing=dict(type='drive', p=0.60), scHold=0.60)),
    ('serve', dict(ready=1, crouch=0.2, swing=dict(type='serve', p=0.5), scHold=0.5)),
    ('lift-60', dict(ready=1, crouch=0.2, swing=dict(type='lift', p=0.60), scHold=0.60)),
]

files = []
with sync_playwright() as p:
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.6, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); document.getElementById('hud').classList.add('hidden'); }")
    for name, st in CASES:
        pg.evaluate("(o) => { window.__SR.poseLab(o, 60); }", st)
        row = []
        for v, js in VIEWS.items():
            pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % js)
            pg.evaluate("() => window.__SR.render()")
            f = os.path.join(OUT, 'pose-%s-%s.png' % (name, v))
            pg.screenshot(path=f)
            row.append(f)
        files.append((name, row))
    b.close()

# 격자 시트 (자세 x 뷰)
cell = (210, 300)
sheet = Image.new('RGB', (cell[0] * 4, cell[1] * len(files)), (245, 247, 248))
dr = ImageDraw.Draw(sheet)
for i, (name, row) in enumerate(files):
    for j, f in enumerate(row):
        im = Image.open(f).convert('RGB').resize(cell, Image.LANCZOS)
        sheet.paste(im, (j * cell[0], i * cell[1]))
        dr.text((j * cell[0] + 4, i * cell[1] + 4), name + '/' + list(VIEWS)[j], fill=(10, 40, 20))
sheet.save(OUT + '/' + (sys.argv[1] if len(sys.argv)>1 else 'before') + '-pose-sheet.png')
print('saved', OUT + '/' + (sys.argv[1] if len(sys.argv)>1 else 'before') + '-pose-sheet.png', sheet.size)
