"""v1.28.10 — 포즈 주도 구간(점프 스매시·가위차기·전위/대각 런지) 연속 프레임 캡처 & 시트.

  python3 test/_sheet12810.py [tag=v12810]

각 컷은 시나리오를 처음부터 target 프레임까지 실제 tick 으로 돌린 뒤(=같은 궤적)
전용 카메라로 렌더해 캡처합니다.
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

tag = sys.argv[1] if len(sys.argv) > 1 else 'v12810'
PORT = 9312
OUT = P.ROOT + '/downloads'
P.serve(PORT)

SETUP_COMMON = r"""
  const S = window.__SR, b = S.body();
  S.input.move.x = 0; S.input.move.y = 0;
  function reset(px, pz) {
    S.setupRally({ shots: 3, px: px, pz: pz });
    S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
    S.P.x = px; S.P.z = pz; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
    S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
    S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0;
    S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0; S.P.stamina = 100;
    b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
    for (let i = 0; i < 45; i++) S.tick(1 / 60);
  }
"""

JS_JUMP = r"""(target) => {""" + SETUP_COMMON + r"""
  reset(0, -1.7);
  S.jump();
  let hitDone = false;
  for (let i = 0; i <= target; i++) {
    if (i === 18) b.swing('jumpSmash', {});
    S.tick(1 / 60);
    if (!hitDone && b.swingState && (b.swingState.t / b.swingState.dur) >= 0.62) {
      S.P.lunge = Math.max(S.P.lunge || 0, 1); S.P.recoverT = 0.75; hitDone = true;
    }
  }
  return { i: target, x: S.P.x, z: S.P.z };
}"""

JS_SCISSOR = r"""(target) => {""" + SETUP_COMMON + r"""
  reset(0, -1.7);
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

JS_FRONT = r"""(target) => {""" + SETUP_COMMON + r"""
  reset(0, -0.85);
  for (let i = 0; i < 36; i++) S.tick(1 / 60);
  S.P.lunge = 1; S.P.recoverT = 0.75;
  for (let i = 0; i <= target; i++) S.tick(1 / 60);
  return { i: target, x: S.P.x, z: S.P.z };
}"""

JS_DIAG = r"""([mx, my, target]) => {""" + SETUP_COMMON + r"""
  reset(0, -1.45);
  S.input.move.x = mx; S.input.move.y = my;
  for (let i = 0; i < 20; i++) S.tick(1 / 60);
  S.input.move.x = 0; S.input.move.y = 0;
  S.tick(1 / 60);
  S.P.lunge = Math.max(S.P.lunge || 0, 0.85); S.P.recoverT = 0.75;
  for (let i = 0; i < target; i++) S.tick(1 / 60);
  return { i: target, x: S.P.x, z: S.P.z };
}"""

CAM_SIDE = "S.camAt(P.x + 3.1, 1.15, P.z + 0.5, P.x, 0.95, P.z, 40);"
CAM_Q = "S.camAt(P.x + 2.3, 1.35, P.z + 2.4, P.x, 0.95, P.z, 42);"
CAM_FRONT = "S.camAt(P.x, 1.15, P.z + 3.3, P.x, 0.95, P.z, 40);"
CAM_FRONT_LOW = "S.camAt(P.x + 0.2, 0.95, P.z + 2.4, P.x, 0.85, P.z, 42);"


def main():
    shots = []
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 520}, device_scale_factor=1.3,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=sheet12810' % PORT, wait_until='load')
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

        # ---- 점프 스매시 (옆 시점) ----
        for i in (0, 2, 8, 14, 18, 25, 31, 38, 44, 50, 51, 52, 56, 60, 65, 70, 78, 79, 80, 84):
            shot(JS_JUMP, i, CAM_SIDE, 'js-side-%02d' % i)
        # 점프 스매시 착지 전후 3/4 시점
        for i in (49, 51, 52, 58, 64, 79, 80):
            shot(JS_JUMP, i, CAM_Q, 'js-q-%02d' % i)

        # ---- 가위차기 (지상 스매시) ----
        for i in (0, 4, 8, 12, 15, 18, 20, 24, 28, 33, 38, 44, 50, 54, 58, 59, 60, 61, 66):
            shot(JS_SCISSOR, i, CAM_SIDE, 'sc-side-%02d' % i)
        for i in (13, 18, 24, 40, 59, 60):
            shot(JS_SCISSOR, i, CAM_Q, 'sc-q-%02d' % i)

        # ---- 전위 런지 ----
        for i in (0, 2, 5, 8, 12, 18, 26, 36, 46, 52, 56, 60, 61, 64, 70):
            shot(JS_FRONT, i, CAM_SIDE, 'fl-side-%02d' % i)
        for i in (8, 14, 22, 52, 61):
            shot(JS_FRONT, i, CAM_FRONT_LOW, 'fl-front-%02d' % i)

        # ---- 대각 런지 (백핸드 쪽) ----
        for i in (10, 13, 16, 20, 26, 34, 46, 58, 62, 65, 69):
            shot(JS_DIAG, [-0.70, -0.70, i], CAM_SIDE, 'dl-side-%02d' % i)
        b.close()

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
    out = os.path.join(OUT, tag + '-sheet-all.png')
    sheet.save(out)
    # 분할 시트 (12컷씩)
    for pi in range((len(shots) + 11) // 12):
        part = shots[pi * 12:(pi + 1) * 12]
        pr = (len(part) + cols - 1) // cols
        sh = Image.new('RGB', (cw * cols, ch * pr), (238, 242, 245))
        d2 = ImageDraw.Draw(sh)
        for i, (name, f) in enumerate(part):
            r, c = divmod(i, cols)
            im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
            sh.paste(im, (c * cw, r * ch))
            d2.rectangle([c * cw, r * ch, c * cw + cw, r * ch + 16], fill=(10, 36, 24))
            d2.text((c * cw + 4, r * ch + 2), name, fill=(225, 255, 215))
        sh.save(os.path.join(OUT, '%s-sheet-%d.png' % (tag, pi)))
    print('saved', out, sheet.size, 'shots', len(shots), 'errs', errs[:5])


if __name__ == '__main__':
    main()
