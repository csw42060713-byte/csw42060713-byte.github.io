"""v1.28.15 — 자세 후보 빠른 반복 확인용 (3시점 그리드 + 실측 출력).

  python3 test/_probe12815.py [smash|jump|both]
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9343
OUT = P.ROOT + '/downloads'

PH = [('load', 0.30, 0.50), ('drop', 0.42, 0.50), ('hit', 0.62, 0.50), ('follow', 0.74, 0.50)]
PHJ = [('load', 0.30, 0.56), ('drop', 0.42, 0.56), ('hit', 0.62, 0.56), ('follow', 0.74, 0.56)]
VIEWS = {
    'front': "S.camAt(P.x, 1.40, P.z + 4.0, P.x, 1.32, P.z, 42);",
    'side': "S.camAt(P.x + 4.0, 1.45, P.z + 0.15, P.x, 1.32, P.z, 42);",
    'q34': "S.camAt(P.x + 2.9, 1.70, P.z + 2.9, P.x, 1.25, P.z, 44);",
}
VIEWS_HI = {
    'front': "S.camAt(P.x, 1.90, P.z + 4.2, P.x, 1.80, P.z, 42);",
    'side': "S.camAt(P.x + 4.2, 1.95, P.z + 0.15, P.x, 1.80, P.z, 42);",
    'q34': "S.camAt(P.x + 3.0, 2.20, P.z + 3.0, P.x, 1.72, P.z, 44);",
}
JUMPS = {
    'load': (0.42, 0.4), 'drop': (0.58, 0.05), 'hit': (0.62, -0.6), 'follow': (0.46, -2.2),
}


def case(scn, ph, p, dur):
    # poseLab 은 update 안에서 swingState.t += dt 를 먼저 하므로, 입력 p 로 실제 p 와 같아지게 보정
    pin = p - (1.0 / 60.0) / dur
    if scn == 'smash':
        return dict(ready=1, crouch=0.2, swing=dict(type='smash', p=pin), scHold=pin * dur)
    j, vy = JUMPS[ph]
    return dict(ready=1, crouch=0.2, jump=j, jumpVy=vy, swing=dict(type='jumpSmash', p=pin), scHold=pin * dur)


def main(which='both'):
    P.serve(PORT)
    cells = []
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 560}, device_scale_factor=1.2,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=probe15' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        for scn in (['smash'] if which == 'smash' else (['jump'] if which == 'jump' else ['smash', 'jump'])):
            for ph, p0, dur in (PH if scn == 'smash' else PHJ):
                st = case(scn, ph, p0, dur)
                r = pg.evaluate("(o) => { const b = window.__SR.body(); const r = window.__SR.poseLab(o, 70);"
                                " const v = (obj) => { const t = {x:0,y:0,z:0}; const V = new (Object.getPrototypeOf(b.root.position).constructor)(0,0,0); obj.getWorldPosition(V); return [ +(V.x-b.root.position.x).toFixed(2), +V.y.toFixed(2), +(V.z-b.root.position.z).toFixed(2) ]; };"
                                " return r; }", st)
                m = pg.evaluate("""() => { const b = window.__SR.body();
                    const w = (o) => { const V = new (Object.getPrototypeOf(b.root.position).constructor)(0,0,0); o.getWorldPosition(V); return [ +(V.x-b.root.position.x).toFixed(2), +V.y.toFixed(2), +(V.z-b.root.position.z).toFixed(2) ]; };
                    const rh = w(b.racketHead), hand = w(b.armL.hand);
                    const d = [rh[0]-hand[0], rh[1]-hand[1], rh[2]-hand[2]];
                    return { rh, dir: d.map(x=>+x.toFixed(2)), hand, elb: w(b.armL.elbow), sh: w(b.armL.shoulder),
                      handL: w(b.armR.hand), tx: +b.torso.rotation.x.toFixed(2), ty: +b.torso.rotation.y.toFixed(2), tz: +b.torso.rotation.z.toFixed(2),
                      hipY: +b.hips.rotation.y.toFixed(2), hy: +b.hips.position.y.toFixed(2),
                      aL: [ +b.armL.shoulder.rotation.x.toFixed(2), -b.armL.shoulder.rotation.z.toFixed(2), +b.armL.elbow.rotation.x.toFixed(2), +b.armL.hand.rotation.x.toFixed(2), +b.armL.hand.rotation.z.toFixed(2), +b.armL.shoulder.rotation.y.toFixed(2) ],
                      aR: [ +b.armR.shoulder.rotation.x.toFixed(2), +b.armR.shoulder.rotation.z.toFixed(2), +b.armR.elbow.rotation.x.toFixed(2) ],
                      ank: [ w(b.legL.ankle), w(b.legR.ankle) ] }; }""")
                print('%-6s %-6s rh %s dir %s hand %s elb %s sh %s' % (scn, ph, m['rh'], m['dir'], m['hand'], m['elb'], m['sh']))
                print('             handL %s torso %s,%s,%s hipsY %s hy %s aL %s aR %s ank %s' % (m['handL'], m['tx'], m['ty'], m['tz'], m['hipY'], m['hy'], m['aL'], m['aR'], m['ank']))
                vv = VIEWS_HI if scn == 'jump' else VIEWS
                for v, js in vv.items():
                    pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % js)
                    f = os.path.join(OUT, 'tmp-probe-%s-%s-%s.png' % (scn, ph, v))
                    pg.screenshot(path=f)
                    cells.append((scn, ph, v, f))
        b.close()
    cw, ch = 280, 400
    rows = max(1, len(cells) // 3)
    sheet = Image.new('RGB', (cw * 3, (ch + 16) * rows), (240, 240, 240))
    dr = ImageDraw.Draw(sheet)
    for i, (scn, ph, v, f) in enumerate(cells):
        r, c = divmod(i // 3, 1)[0] // 1, i % 3
        row = i // 3
        im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
        sheet.paste(im, (c * cw, row * (ch + 16) + 16))
        dr.text((c * cw + 4, row * (ch + 16) + 2), '%s %s %s' % (scn, ph, v), fill=(0, 0, 0))
    sp = os.path.join(OUT, 'tmp-probe-%s.png' % which)
    sheet.save(sp)
    print('sheet', sp, 'errs', errs[:3])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'both')
