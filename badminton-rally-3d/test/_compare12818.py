"""v1.28.18 — 대각 런지 진입·복귀 전환 Before/After 연속 프레임 캡처.

  python3 test/_compare12818.py <tag>            # 예: d12818-before / d12818-after
  python3 test/_compare12818.py compose          # before/after 시트 → downloads/v12818-compare-lunge-entry.png

시나리오는 _pose12810.py 의 JS_SCISSOR / JS_DIAG_LUNGE 와 같은 실제 tick 궤적입니다.
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9361
OUT = P.ROOT + '/downloads'

SETUP = r"""
  const S = window.__SR, b = S.body();
  S.input.move.x = 0; S.input.move.y = 0;
  S.setupRally({ shots: 3, px: 0, pz: -1.7 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.7; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0;
  S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0; S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
"""

JS_SCISSOR = r"""(target) => {""" + SETUP + r"""
  b.swing('smash', {});
  let hitDone = false;
  for (let i = 0; i <= target; i++) {
    S.tick(1 / 60);
    if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
      S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; S.P.bodyJump = 0.22; hitDone = true;
    }
  }
  return { i: target, x: S.P.x, z: S.P.z };
}"""

JS_DIAG = r"""([mx, my, target]) => {
  const S = window.__SR, b = S.body();
  S.input.move.x = 0; S.input.move.y = 0;
  S.setupRally({ shots: 3, px: 0, pz: -1.45 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -1.45; S.P.vx = 0; S.P.vz = 0; S.P.stepT = 0; S.P.stepHold = 0;
  S.P.lunge = 0; S.P.stepKind = ''; S.P.smx = 0; S.P.smz = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  S.input.move.x = mx; S.input.move.y = my;
  for (let i = 0; i < 20; i++) S.tick(1 / 60);
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  for (let i = 0; i < target; i++) S.tick(1 / 60);
  return { i: target, x: S.P.x, z: S.P.z };
}"""

CAM_FEET_SIDE = "S.camAt(P.x + 1.35, 0.50, P.z + 0.95, P.x, 0.08, P.z, 32);"
CAM_BODY_SIDE = "S.camAt(P.x + 2.55, 1.05, P.z + 0.55, P.x, 0.92, P.z, 44);"

DIAGR_FEET = (18, 20, 21, 22, 23, 24, 26, 30)
DIAGR_BODY = (20, 22, 24, 28, 34, 40)
DIAGL_FEET = (18, 20, 21, 22, 23, 24, 26, 30)
DIAGL_BODY = (20, 22, 24, 28, 34, 40)


def capture(tag):
    P.serve(PORT)
    shots = {}
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 300}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=%s' % (PORT, tag), wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                    " document.querySelectorAll('.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,#hud,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
        errs = []
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))

        def shot(scn, args, cam, group, name):
            pg.evaluate(scn, args)
            pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % cam)
            pg.evaluate("() => { document.querySelectorAll('.toast,#toast,.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas').forEach(e=>{ if(e) e.style.display='none'; }); }")
            path = os.path.join(OUT, '%s-%s-%s.png' % (tag, group, name))
            pg.screenshot(path=path)
            shots.setdefault(group, []).append((name, path))

        for i in DIAGR_FEET:
            shot(JS_DIAG, [-0.70, -0.70, i], CAM_FEET_SIDE, 'dr-feet', 'f%02d' % i)
        for i in DIAGR_BODY:
            shot(JS_DIAG, [-0.70, -0.70, i], CAM_BODY_SIDE, 'dr-body', 'f%02d' % i)
        for i in DIAGL_FEET:
            shot(JS_DIAG, [0.70, -0.70, i], CAM_FEET_SIDE, 'dl-feet', 'f%02d' % i)
        for i in DIAGL_BODY:
            shot(JS_DIAG, [0.70, -0.70, i], CAM_BODY_SIDE, 'dl-body', 'f%02d' % i)
        b.close()
    print('captured', tag, {k: len(v) for k, v in shots.items()}, 'errs', errs[:4])


def sheet(tag, group, cols, cw, ch):
    names = sorted(f for f in os.listdir(OUT) if f.startswith(tag + '-' + group + '-') and f.endswith('.png'))
    rows = (len(names) + cols - 1) // cols
    im = Image.new('RGB', (cw * cols, ch * rows), (238, 242, 245))
    dr = ImageDraw.Draw(im)
    for k, nm in enumerate(names):
        r, c = divmod(k, cols)
        cell = Image.open(os.path.join(OUT, nm)).convert('RGB').resize((cw, ch), Image.LANCZOS)
        im.paste(cell, (c * cw, r * ch))
        lab = 'v1.28.17 (before)' if 'before' in tag else 'v1.28.18 (after)'
        dr.rectangle([c * cw, r * ch, c * cw + cw, r * ch + 16], fill=(10, 36, 24))
        dr.text((c * cw + 4, r * ch + 2), '%s  %s %s' % (lab, group, nm[len(tag) + len(group) + 2:-4]), fill=(225, 255, 215))
    return im


def compose():
    blocks = []
    for tag, lab in (('d12818-before', 'v1.28.17 BEFORE'), ('d12818-after', 'v1.28.18 AFTER')):
        for scn, name in (('dr', 'diagFwdR'), ('dl', 'diagFwdL')):
            blocks.append((sheet(tag, '%s-feet' % scn, 8, 215, 165), '%s / %s feet close-up (18·20·21·22·23·24·26·30f)' % (name, lab)))
            blocks.append((sheet(tag, '%s-body' % scn, 6, 260, 300), '%s / %s side (20·22·24·28·34·40f)' % (name, lab)))
    W = max(b[0].width for b in blocks)
    H = sum(b[0].height + 22 for b in blocks)
    out = Image.new('RGB', (W, H), (238, 242, 245))
    y = 0
    for part, title in blocks:
        dr = ImageDraw.Draw(out)
        dr.rectangle([0, y, W, y + 22], fill=(22, 44, 78))
        dr.text((6, y + 4), title, fill=(255, 255, 255))
        out.paste(part, (0, y + 22))
        y += 22 + part.height
    path = os.path.join(OUT, 'v12818-compare-lunge-entry.png')
    out.save(path)
    print('saved', path, out.size)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'd12818-after'
    if arg == 'compose':
        compose()
    else:
        capture(arg)
