"""v1.28.10 — 포즈 구간 신발 접지 근접 캡처 (Before/After 확인용)

  python3 test/_foot12810.py [tag=v12810-before]

시나리오는 _sheet12810.py 와 동일한 실제 tick 궤적이며, 발 근처로 카메라를 붙여 렌더합니다.
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P
import _sheet12810 as SH

tag = sys.argv[1] if len(sys.argv) > 1 else 'v12810-before'
PORT = 9314
OUT = P.ROOT + '/downloads'
P.serve(PORT)

CAM_FEET_SIDE = "S.camAt(P.x + 1.55, 0.28, P.z + 0.55, P.x, 0.10, P.z, 34);"
CAM_FEET_Q = "S.camAt(P.x + 1.25, 0.34, P.z + 1.25, P.x, 0.10, P.z, 34);"


def main():
    shots = []
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 300}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=foot12810' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud').forEach(e=>{ if(e) e.style.display='none'; }); }")
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))

        def shot(scn, args, cam, name):
            pg.evaluate(scn, args)
            pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % cam)
            f = os.path.join(OUT, '%s-%s.png' % (tag, name))
            pg.screenshot(path=f)
            shots.append((name, f))

        for i in (0, 51, 52, 58, 60, 62, 64, 70):
            shot(SH.JS_JUMP, i, CAM_FEET_SIDE, 'f-js-%02d' % i)
        for i in (13, 16, 18, 20, 40, 58, 60):
            shot(SH.JS_SCISSOR, i, CAM_FEET_SIDE, 'f-sc-%02d' % i)
        for i in (8, 11, 27, 31, 41, 52, 61):
            shot(SH.JS_FRONT, i, CAM_FEET_SIDE, 'f-fl-%02d' % i)
        for i in (14, 17, 20, 38, 42, 49, 65, 69):
            shot(SH.JS_DIAG, [-0.70, -0.70, i], CAM_FEET_SIDE, 'f-dl-%02d' % i)
        for i in (42, 60):
            shot(SH.JS_DIAG, [-0.70, -0.70, i], CAM_FEET_Q, 'f-dlq-%02d' % i)
        b.close()

    cols = 4
    cw, ch = 300, 230
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols, ch * rows), (238, 242, 245))
    dr = ImageDraw.Draw(sheet)
    for i, (name, f) in enumerate(shots):
        r, c = divmod(i, cols)
        im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
        sheet.paste(im, (c * cw, r * ch))
        dr.rectangle([c * cw, r * ch, c * cw + cw, r * ch + 16], fill=(10, 36, 24))
        dr.text((c * cw + 4, r * ch + 2), name, fill=(225, 255, 215))
    out = os.path.join(OUT, tag + '-feet-sheet.png')
    sheet.save(out)
    print('saved', out, sheet.size, 'shots', len(shots), 'errs', errs[:5])


if __name__ == '__main__':
    main()
