"""v1.28.29 — 반바지 허리/엉덩이 이음새 근접 캡처(점프 스매시 load/drop · 스매시 load · 클리어 load).

  python3 test/_hip12829.py <tag> [sheet_name]
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9391
OUT = P.ROOT + '/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
SHEET = sys.argv[2] if len(sys.argv) > 2 else ('hip12829-%s.png' % TAG)


def pin(p, dur):
    return round(p - (1.0 / 60.0) / dur, 5)


def sw(type_, p, dur):
    return dict(type=type_, p=pin(p, dur), bh=False), round(p * dur, 4)


CASES = []
s, h = sw('jumpSmash', 0.30, 0.56)
CASES.append(('jsm-load', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=s, scHold=h)))
s, h = sw('jumpSmash', 0.42, 0.56)
CASES.append(('jsm-drop', dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=s, scHold=h)))
s, h = sw('smash', 0.30, 0.50)
CASES.append(('sm-load', dict(ready=1, crouch=0.2, swing=s, scHold=h)))
s, h = sw('smash', 0.42, 0.50)
CASES.append(('sm-drop', dict(ready=1, crouch=0.2, swing=s, scHold=h)))
s, h = sw('clear', 0.30, 0.46)
CASES.append(('clr-load', dict(ready=1, crouch=0.2, swing=s, scHold=h)))
s, h = sw('drop', 0.28, 0.46)
CASES.append(('drop-load', dict(ready=1, crouch=0.2, swing=s, scHold=h)))
s, h = sw('smash', 0.30, 0.50)
CASES.append(('bhsm-load', dict(ready=1, crouch=0.2, swing=dict(s, bh=True), scHold=h)))
s, h = sw('clear', 0.30, 0.46)
CASES.append(('bhclr-load', dict(ready=1, crouch=0.2, swing=dict(s, bh=True), scHold=h)))

VIEWS = {
    'bl': "S.camAt(P.x - 0.62, 1.10, P.z - 1.05, P.x - 0.02, 0.92, P.z, 34);",   # 3인칭 카메라 왼쪽-뒤 근접
    'br': "S.camAt(P.x + 0.62, 1.10, P.z - 1.05, P.x + 0.02, 0.92, P.z, 34);",   # 오른쪽-뒤 근접
    'lf': "S.camAt(P.x - 1.45, 0.98, P.z + 0.10, P.x, 0.92, P.z, 34);",         # 왼쪽 옆
    'bk': "S.camAt(P.x + 0.05, 1.02, P.z - 1.45, P.x, 0.92, P.z, 34);",         # 정뒤
}

cams = {}
with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 280, 'height': 300}, device_scale_factor=1.4,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=hip%s' % (PORT, TAG), wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
    for name, st in CASES:
        pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st)
        for v, js in VIEWS.items():
            pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s }" % js)
            fp = os.path.join(OUT, 'hip12829-%s-%s-%s.png' % (TAG, name, v))
            pg.screenshot(path=fp)
    print('captured', len(CASES), 'errs', errs[:3])
    b.close()

# 시트: 행=자세, 열=뷰
cw, ch = 280, 300
sheet = Image.new('RGB', (cw * len(VIEWS), (ch + 18) * len(CASES)), (20, 22, 26))
d = ImageDraw.Draw(sheet)
for r, (name, _) in enumerate(CASES):
    for c, v in enumerate(VIEWS):
        fp = os.path.join(OUT, 'hip12829-%s-%s-%s.png' % (TAG, name, v))
        im = Image.open(fp).convert('RGB').resize((cw, ch))
        sheet.paste(im, (c * cw, r * (ch + 18) + 18))
        d.text((c * cw + 6, r * (ch + 18) + 3), '%s · %s' % (name, v), fill=(255, 220, 90))
sheet.save(os.path.join(OUT, SHEET))
print('sheet', os.path.join(OUT, SHEET))
