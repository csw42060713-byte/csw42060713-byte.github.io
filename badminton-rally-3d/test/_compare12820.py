"""v1.28.20 — 복귀 첫 걸음(29f)·IK 걷기 지지발 접지·복귀 정착(73~88f) Before/After 프레임 캡처.

  python3 test/_compare12820.py <tag>            # 예: d12820-before / d12820-after
  python3 test/_compare12820.py compose          # before/after 시트 → downloads/v12820-compare-recovery.png

시나리오는 verify-v12818.py 의 JS_DIAG_LUNGE / JS_FRONT_LUNGE 와 같은 실제 tick 궤적입니다.
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9362
OUT = P.ROOT + '/downloads'

JS_DIAG = r"""(args) => {
  const mx = args[0], my = args[1], target = args[2];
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

JS_FL = r"""(target) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: 0, pz: -0.85 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -0.85; S.P.vx = 0; S.P.vz = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0; S.P.recoverT = 0;
  S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpWind = 0; S.P.land = 0;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 36; i++) S.tick(1 / 60);
  S.P.lunge = 1; S.P.recoverT = 0.75;
  for (let i = 0; i < target; i++) S.tick(1 / 60);
  return { i: target, x: S.P.x, z: S.P.z };
}"""

CAM_FEET = "S.camAt(P.x + 1.35, 0.42, P.z + 0.95, P.x, 0.05, P.z, 30);"

GROUPS = [
    ('dr-step', [-0.70, -0.70], (28, 29, 30, 31, 33, 35), 'diagFwdR recovery first step feet close-up (28,29,30,31,33,35f)'),
    ('dl-step', [0.70, -0.70], (28, 29, 30, 31, 33, 35), 'diagFwdL recovery first step feet close-up (28,29,30,31,33,35f)'),
    ('dr-settle', [-0.70, -0.70], (74, 78, 82, 84, 86, 88), 'diagFwdR recovery settle feet close-up (74,78,82,84,86,88f)'),
    ('dl-settle', [0.70, -0.70], (74, 78, 82, 84, 86, 88), 'diagFwdL recovery settle feet close-up (74,78,82,84,86,88f)'),
    ('fl-feet', None, (19, 20, 21, 34, 50, 62), 'frontLunge IK walk feet close-up (19,20,21,34,50,62f)'),
]


def capture(tag):
    P.serve(PORT)
    shots = {}
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 260}, device_scale_factor=1.4,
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
        for gname, mv, frames, _ in GROUPS:
            for i in frames:
                if mv is not None:
                    pg.evaluate(JS_DIAG, [mv[0], mv[1], i])
                else:
                    pg.evaluate(JS_FL, i)
                pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % CAM_FEET)
                pg.evaluate("() => { document.querySelectorAll('.toast,#toast,.hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas').forEach(e=>{ if(e) e.style.display='none'; }); }")
                path = os.path.join(OUT, '%s-%s-f%02d.png' % (tag, gname, i))
                pg.screenshot(path=path)
                shots.setdefault(gname, []).append((i, path))
        b.close()
    print('captured', tag, {k: len(v) for k, v in shots.items()}, 'errs', errs[:4])


def row(tag, gname, frames, cw=286, ch=190):
    im = Image.new('RGB', (cw * len(frames), ch), (238, 242, 245))
    dr = ImageDraw.Draw(im)
    lab = 'BEFORE v1.28.19' if 'before' in tag else 'AFTER v1.28.20'
    for k, i in enumerate(frames):
        p = os.path.join(OUT, '%s-%s-f%02d.png' % (tag, gname, i))
        if not os.path.exists(p):
            continue
        cell = Image.open(p).convert('RGB').resize((cw, ch), Image.LANCZOS)
        im.paste(cell, (k * cw, 0))
        dr.rectangle([k * cw, 0, k * cw + cw, 16], fill=(10, 36, 24))
        dr.text((k * cw + 4, 2), '%s %s f%02d' % (lab, gname, i), fill=(225, 255, 215))
    return im


def compose():
    blocks = []
    for gname, mv, frames, title in GROUPS:
        blocks.append((title, row('d12820-before', gname, frames), row('d12820-after', gname, frames)))
    W = max(max(a.width, b.width) for _, a, b in blocks)
    H = sum(22 + a.height + b.height + 6 for _, a, b in blocks)
    out = Image.new('RGB', (W, H), (238, 242, 245))
    y = 0
    for title, rb, ra in blocks:
        dr = ImageDraw.Draw(out)
        dr.rectangle([0, y, W, y + 22], fill=(22, 44, 78))
        dr.text((6, y + 4), title, fill=(255, 255, 255))
        out.paste(rb, (0, y + 22))
        out.paste(ra, (0, y + 22 + rb.height + 6))
        y += 22 + rb.height + ra.height + 6
    path = os.path.join(OUT, 'v12820-compare-recovery.png')
    out.save(path)
    print('saved', path, out.size)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'd12820-after'
    if arg == 'compose':
        compose()
    else:
        capture(arg)
