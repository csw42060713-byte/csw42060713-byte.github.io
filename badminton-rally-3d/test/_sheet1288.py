"""v1.28.8 — 좌·우 사이드 샤세 + 대각 런지(포핸드/백핸드 쪽) 연속 프레임 캡처 & 시트.

  python3 test/_sheet1288.py [tag=v1288]
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v1288'
PORT = 9303
OUT = P.ROOT + '/downloads'
P.serve(PORT)

CAM_CHASSE = "S.camAt(P.x + 0.2, 1.25, P.z + 3.0, P.x, 0.95, P.z, 42);"
CAM_CHASSE_ZOOM = "S.camAt(P.x + 0.2, 1.05, P.z + 2.0, P.x, 0.86, P.z, 34);"
CAM_LUNGE = "S.camAt(P.x + 2.9, 1.25, P.z + 2.3, P.x, 0.95, P.z, 44);"


def main():
    shots = []
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 520}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=sheet1288' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=40000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud').forEach(e=>{ if(e) e.style.display='none'; }); }")
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))

        # ---------- 사이드 샤세 (실제 입력, 오른쪽/왼쪽) ----------
        for label, d in (('R', 1), ('L', -1)):
            pg.evaluate("""([d]) => { const S = window.__SR, b = S.body();
                S.setupRally({ shots: 3, px: 0, pz: -1.2 }); S.G.phase='rally'; S.G.sh.serveHold=true; S.G.lastHit='ai';
                S.P.x=0; S.P.z=-1.2; S.P.vx=0; S.P.vz=0; S.P.stepT=0; S.P.stepHold=0; S.P.lunge=0; S.P.smx=0; S.P.smz=0;
                b.ik.dirX=-d; b.ik.dirZ=0; b.ik.last=''; b.ik.init=false; b.ik.spdS=0;
                S.input.move.x=d; S.input.move.y=0; }""", [d])
            for i in range(30):
                pg.evaluate("() => window.__SR.tick(1/60)")
                if i in (14, 18, 19, 20, 26, 28):
                    pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % CAM_CHASSE)
                    pg.evaluate("() => window.__SR.render()")
                    f = os.path.join(OUT, '%s-chasse-%s-%d.png' % (tag, label, i))
                    pg.screenshot(path=f)
                    shots.append(('chasse-%s-%d' % (label, i), f))
                    if label == 'R' and i in (19, 20):
                        pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % CAM_CHASSE_ZOOM)
                        pg.evaluate("() => window.__SR.render()")
                        fz = os.path.join(OUT, '%s-chasse-R-%d-zoom.png' % (tag, i))
                        pg.screenshot(path=fz)
                        shots.append(('chasse-R-%d-zoom' % i, fz))
                        if i == 19:
                            pg.screenshot(path=os.path.join(OUT, '%s-chasse-R-max.png' % tag))
            pg.evaluate("() => { const S = window.__SR; S.input.move.x=0; S.input.move.y=0; }")

        # ---------- 대각 런지 (포핸드 쪽 = diagFwdL(mx +0.7) / 백핸드 쪽 = diagFwdR(mx -0.7)) ----------
        for label, mx, my in (('bh-side', -0.70, -0.70), ('fh-side', 0.70, -0.70)):
            pg.evaluate("""([mx, my]) => { const S = window.__SR, b = S.body();
                S.setupRally({ shots: 3, px: 0, pz: -1.45 }); S.G.phase='rally'; S.G.sh.serveHold=true; S.G.lastHit='ai';
                S.P.x=0; S.P.z=-1.45; S.P.vx=0; S.P.vz=0; S.P.stepT=0; S.P.stepHold=0; S.P.lunge=0; S.P.stepKind=''; S.P.smx=0; S.P.smz=0;
                b.ik.last=''; b.ik.init=false; b.ik.dirX=0; b.ik.dirZ=0;
                S.input.move.x=mx; S.input.move.y=my; }""", [mx, my])
            for i in range(24):
                pg.evaluate("() => window.__SR.tick(1/60)")
                if i in (12, 15, 18, 20, 22):
                    pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % CAM_LUNGE)
                    pg.evaluate("() => window.__SR.render()")
                    f = os.path.join(OUT, '%s-lunge-%s-go-%d.png' % (tag, label, i))
                    pg.screenshot(path=f)
                    shots.append(('lunge-%s-go-%d' % (label, i), f))
            pg.evaluate("() => { const S = window.__SR; S.input.move.x=0; S.input.move.y=0; S.tick(1/60); S.G.phase='rally'; S.P.lunge = Math.max(S.P.lunge||0, 0.85); S.P.recoverT = 0.75; }")
            for j in range(1, 62):
                pg.evaluate("() => window.__SR.tick(1/60)")
                if j in (6, 20, 40):
                    pg.evaluate("() => { const S = window.__SR; const P = S.state().p; %s }" % CAM_LUNGE)
                    pg.evaluate("() => window.__SR.render()")
                    f = os.path.join(OUT, '%s-lunge-%s-rec-%d.png' % (tag, label, j))
                    pg.screenshot(path=f)
                    shots.append(('lunge-%s-rec-%d' % (label, j), f))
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
