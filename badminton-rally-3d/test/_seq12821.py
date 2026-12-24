"""v1.28.21 — 스윙 중간 프레임(보간 포함) 뒷모습 시퀀스 캡처.

  python3 test/_seq12821.py before|after [smash clear drop bclr]
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9371
OUT = P.ROOT + '/downloads'
PS = [0.04, 0.12, 0.20, 0.30, 0.36, 0.42, 0.48, 0.53, 0.58, 0.62, 0.68, 0.74, 0.80, 0.88, 0.96]
TYPES = {
    'smash': ('smash', 0.50, False),
    'jsmash': ('jumpSmash', 0.56, False),
    'clear': ('clear', 0.46, False),
    'drop': ('drop', 0.46, False),
    'bclr': ('clear', 0.46, True),
    'bsmash': ('smash', 0.50, True),
}
CAM = "S.camAt(P.x + 0.30, 2.00, P.z - 3.1, P.x, 1.12, P.z + 0.8, 46);"
CW, CH = 200, 240


def pin(p, dur):
    return round(p - (1.0 / 60.0) / dur, 5)


def capture(tag, only=None):
    P.serve(PORT)
    names = only or list(TYPES)
    shots = {}
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 300, 'height': 360}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (PORT, tag), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
        for nm in names:
            ty, dur, bh = TYPES[nm]
            for i, pp in enumerate(PS):
                st = dict(ready=1, crouch=0.2, swing=dict(type=ty, p=pin(pp, dur), bh=bh), scHold=round(pp * dur, 4))
                if ty == 'jumpSmash':
                    st['jump'] = 0.30 + 0.35 * min(1, pp / 0.62); st['jumpVy'] = 0.4 if pp < 0.62 else -0.6
                pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st)
                pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s }" % CAM)
                pg.screenshot(path=os.path.join(OUT, 'sq12821-%s-%s-%02d.png' % (tag, nm, i)))
            shots[nm] = len(PS)
        b.close()
    print('captured', tag, shots)


def compose(tag):
    names = list(TYPES)
    sheet = Image.new('RGB', (CW * len(PS), (CH + 16) * len(names)), (236, 240, 244))
    dr = ImageDraw.Draw(sheet)
    for r, nm in enumerate(names):
        y0 = r * (CH + 16)
        dr.rectangle([0, y0, sheet.width, y0 + 15], fill=(14, 40, 60) if tag == 'before' else (18, 70, 44))
        dr.text((4, y0 + 2), '%s %s   p=%s' % (tag.upper(), nm, ','.join('%.2f' % x for x in PS)), fill=(230, 240, 255))
        for i in range(len(PS)):
            pth = os.path.join(OUT, 'sq12821-%s-%s-%02d.png' % (tag, nm, i))
            if os.path.exists(pth):
                sheet.paste(Image.open(pth).convert('RGB').resize((CW, CH), Image.LANCZOS), (i * CW, y0 + 16))
    path = os.path.join(OUT, 'v12821-seq-%s.png' % tag)
    sheet.save(path)
    print('saved', path, sheet.size)


if __name__ == '__main__':
    if sys.argv[1] == 'compose':
        compose(sys.argv[2] if len(sys.argv) > 2 else 'after')
    else:
        capture(sys.argv[1], sys.argv[2:] or None)
