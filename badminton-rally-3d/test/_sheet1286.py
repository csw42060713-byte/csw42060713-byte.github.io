"""v1.28.6 — 백핸드 드롭/스매시 · 대각 런지 · 사이드 샤세 연속 프레임 시트 저장.

  python3 test/_sheet1286.py [outname]
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v1286'
PORT = 9299
OUT = P.ROOT + '/downloads'
P.serve(PORT)

BHDROP = [
    ('bh-drop-30', dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.30, bh=True), scHold=0.30 * 0.46)),
    ('bh-drop-60', dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.60, bh=True), scHold=0.60 * 0.46)),
    ('bh-drop-74', dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.74, bh=True), scHold=0.74 * 0.46)),
    ('bh-drop-86', dict(ready=1, crouch=0.2, swing=dict(type='drop', p=0.86, bh=True), scHold=0.86 * 0.46)),
]
BHSMASH = [
    ('bh-smash-30', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.30, bh=True), scHold=0.30 * 0.5)),
    ('bh-smash-62', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.62, bh=True), scHold=0.62 * 0.5)),
    ('bh-smash-74', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.74, bh=True), scHold=0.74 * 0.5)),
    ('bh-smash-88', dict(ready=1, crouch=0.2, swing=dict(type='smash', p=0.88, bh=True), scHold=0.88 * 0.5)),
]

CAM_SIDE = "S.camAt(P.x, 1.30, P.z + 3.3, P.x, 1.15, P.z, 40);"
CAM_SIDE_R = "S.camAt(P.x + 3.3, 1.30, P.z + 0.1, P.x, 1.1, P.z, 40);"
CAM_FRONT_R = "S.camAt(P.x + 2.6, 1.35, P.z + 2.6, P.x, 1.05, P.z, 42);"


def main():
    shots = []  # (label, path)
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 520}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=sheet1286' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud').forEach(e=>{ if(e) e.style.display='none'; }); }")
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))

        # --- poses ---
        for group, cam in ((BHDROP, CAM_SIDE_R), (BHSMASH, CAM_SIDE_R)):
            for name, st in group:
                pg.evaluate("(o) => window.__SR.poseLab(o, 70)", st)
                P0 = pg.evaluate("() => window.__SR.state().p")
                pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % cam)
                pg.evaluate("() => window.__SR.render()")
                f = os.path.join(OUT, '%s-%s.png' % (tag, name))
                pg.screenshot(path=f)
                shots.append((name, f))
        # front view of impacts
        for name, st in (('bh-drop-60-front', BHDROP[1][1]), ('bh-smash-62-front', BHSMASH[1][1])):
            pg.evaluate("(o) => window.__SR.poseLab(o, 70)", st)
            pg.evaluate("() => { const S = window.__SR; const P = S.state().p; S.camAt(P.x + 2.4, 1.35, P.z + 2.6, P.x, 1.05, P.z, 42); }")
            pg.evaluate("() => window.__SR.render()")
            f = os.path.join(OUT, '%s-%s.png' % (tag, name))
            pg.screenshot(path=f)
            shots.append((name, f))

        # --- diagonal lunge (real input) ---
        pg.evaluate("() => { const S = window.__SR; S.setupRally({ shots: 3, px: 0, pz: -1.45 }); S.G.phase='rally'; S.G.sh.serveHold=true; S.G.lastHit='ai'; S.P.x=0; S.P.z=-1.45; S.P.vx=0; S.P.vz=0; S.P.stepT=0; S.P.stepHold=0; S.P.lunge=0; S.P.smx=0; S.P.smz=0; S.input.move.x=-0.70; S.input.move.y=-0.70; }")
        # step frames 13..18 then release
        frames = []
        for i in range(24):
            pg.evaluate("() => window.__SR.tick(1/60)")
            if i in (12, 15, 18, 20, 22):
                S0 = pg.evaluate("() => { const S = window.__SR; const P = S.P; return {x:P.x, z:P.z, step:P.stepKind}; }")
                pg.evaluate("() => { const S = window.__SR; const P = S.state().p; S.camAt(P.x + 2.9, 1.25, P.z + 2.3, P.x, 0.95, P.z, 44); }")
                pg.evaluate("() => window.__SR.render()")
                f = os.path.join(OUT, '%s-lunge-go-%d.png' % (tag, i))
                pg.screenshot(path=f)
                shots.append(('lunge-go-%d' % i, f))
        pg.evaluate("() => { const S = window.__SR; S.input.move.x=0; S.input.move.y=0; S.tick(1/60); S.G.phase='rally'; S.P.lunge = Math.max(S.P.lunge||0, 0.85); S.P.recoverT = 0.75; }")
        for j in range(1, 62):
            pg.evaluate("() => window.__SR.tick(1/60)")
            if j in (6, 20, 40, 58):
                pg.evaluate("() => { const S = window.__SR; const P = S.state().p; S.camAt(P.x + 2.9, 1.25, P.z + 2.3, P.x, 0.95, P.z, 44); }")
                pg.evaluate("() => window.__SR.render()")
                f = os.path.join(OUT, '%s-lunge-rec-%d.png' % (tag, j))
                pg.screenshot(path=f)
                shots.append(('lunge-rec-%d' % j, f))

        # --- side chasse (real input, right & left) ---
        for label, d in (('R', 1), ('L', -1)):
            pg.evaluate("""([d]) => { const S = window.__SR, b = S.body();
                S.setupRally({ shots: 3, px: 0, pz: -1.2 }); S.G.phase='rally'; S.G.sh.serveHold=true; S.G.lastHit='ai';
                S.P.x=0; S.P.z=-1.2; S.P.vx=0; S.P.vz=0; S.P.stepT=0; S.P.stepHold=0; S.P.lunge=0; S.P.smx=0; S.P.smz=0;
                b.ik.dirX=-d; b.ik.dirZ=0; b.ik.last=''; b.ik.init=false; b.ik.spdS=0;
                S.input.move.x=d; S.input.move.y=0; }""", [d])
            for i in range(30):
                pg.evaluate("() => window.__SR.tick(1/60)")
                if i in (14, 20, 26):
                    pg.evaluate("() => { const S = window.__SR; const P = S.state().p; S.camAt(P.x + 0.2, 1.25, P.z + 3.0, P.x, 0.95, P.z, 42); }")
                    pg.evaluate("() => window.__SR.render()")
                    f = os.path.join(OUT, '%s-chasse-%s-%d.png' % (tag, label, i))
                    pg.screenshot(path=f)
                    shots.append(('chasse-%s-%d' % (label, i), f))
            pg.evaluate("() => { const S = window.__SR; S.input.move.x=0; S.input.move.y=0; }")
        b.close()

    # sheet: 4 columns
    cols = 4
    cw, ch = 300, 400
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols, ch * rows), (238, 242, 245))
    dr = ImageDraw.Draw(sheet)
    for i, (name, f) in enumerate(shots):
        r, c = divmod(i, cols)
        im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
        sheet.paste(im, (c * cw, r * ch))
        dr.rectangle([c * cw, r * ch, c * cw + cw, r * ch + 16], fill=(10, 36, 24))
        dr.text((c * cw + 4, r * ch + 2), name, fill=(225, 255, 215))
    out = os.path.join(OUT, tag + '-sheet.png')
    sheet.save(out)
    print('saved', out, sheet.size, 'shots', len(shots), 'errs', errs)


if __name__ == '__main__':
    main()
