"""v1.28.21 — 뒷자세(3인칭 뒤 시점) + 실제 배드민턴 자세 진단 캡처.

  python3 test/_stance12821.py before           # 캡처 + 시트
  python3 test/_stance12821.py after
  python3 test/_stance12821.py compose          # before/after 비교 시트

poseLab 고정 자세를 '뒤(3인칭 게임과 같은 방향)' 과 '옆' 에서 찍습니다.
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9365
OUT = P.ROOT + '/downloads'


def pin(p, dur):
    return round(p - (1.0 / 60.0) / dur, 5)


def sw(type_, p, dur=None, bh=False):
    if dur is None:
        dur = 0.56 if type_ == 'jumpSmash' else (0.50 if type_ == 'smash' else 0.46)
    pp = pin(p, dur)
    return dict(type=type_, p=pp, bh=bh), round(p * dur, 4)


CASES = []
def add(name, st):
    CASES.append((name, st))

add('ready', dict(ready=1, crouch=0.12))
add('recv', dict(ready=1, crouch=0.30, recv=1))
add('defend', dict(ready=1, crouch=0.50, defend=1))
add('serve', dict(ready=1, crouch=0.2, serveHold=1))
for nm, ty, p in (('sm-load', 'smash', 0.30), ('sm-drop', 'smash', 0.42), ('sm-hit', 'smash', 0.62), ('sm-follow', 'smash', 0.74)):
    s, h = sw(ty, p); add(nm, dict(ready=1, crouch=0.2, swing=s, scHold=h))
for nm, p in (('jsm-load', 0.30), ('jsm-hit', 0.62), ('jsm-follow', 0.74)):
    jh = {0.30: (0.42, 0.4), 0.62: (0.62, -0.6), 0.74: (0.46, -2.2)}[p]
    s, h = sw('jumpSmash', p); add(nm, dict(ready=1, crouch=0.2, jump=jh[0], jumpVy=jh[1], swing=s, scHold=h))
for nm, ty, p, dur in (('clr-load', 'clear', 0.30, 0.46), ('clr-hit', 'clear', 0.62, 0.46), ('clr-follow', 'clear', 0.74, 0.46),
                       ('drop-load', 'drop', 0.28, 0.46), ('drop-hit', 'drop', 0.60, 0.46),
                       ('drv-load', 'drive', 0.30, 0.46), ('drv-hit', 'drive', 0.52, 0.46),
                       ('hair-back', 'hairpin', 0.30, 0.46), ('hair-hit', 'hairpin', 0.46, 0.46),
                       ('under-back', 'under', 0.30, 0.46), ('under-hit', 'under', 0.58, 0.46), ('under-follow', 'under', 0.74, 0.46)):
    s, h = sw(ty, p, dur); add(nm, dict(ready=1, crouch=0.2, swing=s, scHold=h))
for nm, ty, p, dur, bh in (('bhclr-load', 'clear', 0.30, 0.46, True), ('bhclr-hit', 'clear', 0.62, 0.46, True),
                           ('bhdrop-load', 'drop', 0.28, 0.46, True), ('bhdrop-hit', 'drop', 0.60, 0.46, True),
                           ('bhsm-load', 'smash', 0.30, 0.50, True), ('bhsm-hit', 'smash', 0.62, 0.50, True),
                           ('bhund-hit', 'under', 0.58, 0.46, True)):
    s, h = sw(ty, p, dur, True); add(nm, dict(ready=1, crouch=0.2, swing=dict(s, bh=True), scHold=h))

VIEWS = {
    'back': "S.camAt(P.x + 0.30, 2.00, P.z - 3.1, P.x, 1.12, P.z + 0.8, 46);",
    'side': "S.camAt(P.x + 3.3, 1.30, P.z + 0.15, P.x, 1.02, P.z, 40);",
}
CW, CH = 236, 280


def capture(tag):
    P.serve(PORT)
    errs = []
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 300, 'height': 360}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (PORT, tag), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
        for name, st in CASES:
            pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st)
            for v, js in VIEWS.items():
                pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s }" % js)
                pg.screenshot(path=os.path.join(OUT, 'st12821-%s-%s-%s.png' % (tag, name, v)))
        b.close()
    print('captured', tag, len(CASES), 'errs', errs[:4])


def compose():
    cols = 3
    rows = (len(CASES) + cols - 1) // cols
    bw, bh = CW * 2, CH * 2 + 40  # before(back,side) / after(back,side)
    cw, ch = CW * 2 + 8, CH + 30
    sheet = Image.new('RGB', (cw * cols, ch * rows), (236, 240, 244))
    dr = ImageDraw.Draw(sheet)
    for i, (name, _) in enumerate(CASES):
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        dr.rectangle([x0, y0, x0 + cw, y0 + 16], fill=(14, 40, 60))
        dr.text((x0 + 4, y0 + 2), 'v1.28.20 BEFORE  ' + name, fill=(230, 245, 255))
        for j, v in enumerate(('back', 'side')):
            pth = os.path.join(OUT, 'st12821-before-%s-%s.png' % (name, v))
            if os.path.exists(pth):
                sheet.paste(Image.open(pth).convert('RGB').resize((CW, CH), Image.LANCZOS), (x0 + j * (CW + 8) + (0 if j == 0 else 0), y0 + 16))
        dr.rectangle([0, y0 + 16 + CH, x0 + cw, y0 + 16 + CH + 14], fill=(0, 0, 0))
    # simpler: two separate sheets (before / after) of back|side per case
    for tag in ('before', 'after'):
        s2 = Image.new('RGB', (cw * cols, (CH + 18) * rows), (236, 240, 244))
        d2 = ImageDraw.Draw(s2)
        for i, (name, _) in enumerate(CASES):
            r, c = divmod(i, cols)
            x0, y0 = c * cw, r * (CH + 18)
            d2.rectangle([x0, y0, x0 + cw, y0 + 15], fill=(14, 40, 60) if tag == 'before' else (18, 70, 44))
            d2.text((x0 + 4, y0 + 2), '%s  %s   [back | side]' % (tag.upper(), name), fill=(230, 245, 255))
            for j, v in enumerate(('back', 'side')):
                pth = os.path.join(OUT, 'st12821-%s-%s-%s.png' % (tag, name, v))
                if os.path.exists(pth):
                    s2.paste(Image.open(pth).convert('RGB').resize((CW, CH), Image.LANCZOS), (x0 + j * CW + j * 0, y0 + 16))
        path = os.path.join(OUT, 'v12821-stance-%s.png' % tag)
        s2.save(path)
        print('saved', path, s2.size)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'before'
    if arg == 'compose':
        compose()
    else:
        capture(arg)
