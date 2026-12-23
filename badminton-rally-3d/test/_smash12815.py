"""v1.28.15 — 스매시/점프 스매시 자세 교정 Before/After 캡처 + 실측.

  python3 test/_smash12815.py before      # 수정 전 캡처 (downloads/sm12815-before-*.png + metrics json)
  python3 test/_smash12815.py after       # 수정 후 캡처
  python3 test/_smash12815.py game        # 실제 게임 3인칭 시점 스매시 캡처
  python3 test/_smash12815.py compose     # before/after 비교 시트 → downloads/v12815-compare-smash.png / -jumpsmash.png
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9341
OUT = P.ROOT + '/downloads'

# p 구간: 0.30 테이크백(로드) · 0.42 라켓 드롭 · 0.62 임팩트(정타) · 0.74 팔로스루
PHASES = ['load', 'drop', 'hit', 'follow']

# poseLab 은 update 안에서 swingState.t += dt 를 먼저 하므로, 입력 p 로 실제 p 와 같아지게 보정
def _pin(p, dur):
    return round(p - (1.0 / 60.0) / dur, 5)

SMASH_CASE = {
    'load': dict(ready=1, crouch=0.2, swing=dict(type='smash', p=_pin(0.30, 0.50)), scHold=_pin(0.30, 0.50) * 0.50),
    'drop': dict(ready=1, crouch=0.2, swing=dict(type='smash', p=_pin(0.42, 0.50)), scHold=_pin(0.42, 0.50) * 0.50),
    'hit': dict(ready=1, crouch=0.2, swing=dict(type='smash', p=_pin(0.62, 0.50)), scHold=_pin(0.62, 0.50) * 0.50),
    'follow': dict(ready=1, crouch=0.2, swing=dict(type='smash', p=_pin(0.74, 0.50)), scHold=_pin(0.74, 0.50) * 0.50),
}
JUMP_CASE = {
    'load': dict(ready=1, crouch=0.2, jump=0.42, jumpVy=0.4, swing=dict(type='jumpSmash', p=_pin(0.30, 0.56)), scHold=_pin(0.30, 0.56) * 0.56),
    'drop': dict(ready=1, crouch=0.2, jump=0.58, jumpVy=0.05, swing=dict(type='jumpSmash', p=_pin(0.42, 0.56)), scHold=_pin(0.42, 0.56) * 0.56),
    'hit': dict(ready=1, crouch=0.2, jump=0.62, jumpVy=-0.6, swing=dict(type='jumpSmash', p=_pin(0.62, 0.56)), scHold=_pin(0.62, 0.56) * 0.56),
    'follow': dict(ready=1, crouch=0.2, jump=0.46, jumpVy=-2.2, swing=dict(type='jumpSmash', p=_pin(0.74, 0.56)), scHold=_pin(0.74, 0.56) * 0.56),
}

VIEWS = {
    'front': "S.camAt(P.x, 1.40, P.z + 4.0, P.x, 1.32, P.z, 42);",
    'side': "S.camAt(P.x + 4.0, 1.45, P.z + 0.15, P.x, 1.32, P.z, 42);",
    'q34': "S.camAt(P.x + 2.9, 1.70, P.z + 2.9, P.x, 1.25, P.z, 44);",
}
VIEWS_HI = {  # 점프 스매시 — 체공 높이만큼 시선/카메라를 올림
    'front': "S.camAt(P.x, 1.90, P.z + 4.2, P.x, 1.80, P.z, 42);",
    'side': "S.camAt(P.x + 4.2, 1.95, P.z + 0.15, P.x, 1.80, P.z, 42);",
    'q34': "S.camAt(P.x + 3.0, 2.20, P.z + 3.0, P.x, 1.72, P.z, 44);",
}

METRICS_JS = """() => {
  const b = window.__SR.body();
  const v = (o, dx, dy, dz) => {
    const t = { x: dx || 0, y: dy || 0, z: dz || 0 };
    // root 상대 로컬→월드 (root 회전 없음, faceYaw 0)
    // poseLab 의 wp 와 같은 방식: localToWorld
    const V = new (Object.getPrototypeOf(b.root.position).constructor)(t.x, t.y, t.z);
    o.localToWorld(V);
    return [ +(V.x - b.root.position.x).toFixed(3), +V.y.toFixed(3), +(V.z - b.root.position.z).toFixed(3) ];
  };
  const rh = b.racketHead ? v(b.racketHead) : null;
  const hand = v(b.armL.hand);
  const dir = rh ? [ +(rh[0]-hand[0]).toFixed(3), +(rh[1]-hand[1]).toFixed(3), +(rh[2]-hand[2]).toFixed(3) ] : null;
  return {
    racketHead: rh, racketDir: dir,
    hand: hand, elbow: v(b.armL.elbow), shoulder: v(b.armL.shoulder),
    handL: v(b.armR.hand), elbowL: v(b.armR.elbow),
    head: v(b.head), hip: v(b.hips), ankle: [v(b.legL.ankle), v(b.legR.ankle)],
    torso: [ +b.torso.rotation.x.toFixed(2), +b.torso.rotation.y.toFixed(2), +b.torso.rotation.z.toFixed(2) ],
    hipsRotY: +b.hips.rotation.y.toFixed(2),
    armL: [ +b.armL.shoulder.rotation.x.toFixed(2), +b.armL.shoulder.rotation.z.toFixed(2), +b.armL.elbow.rotation.x.toFixed(2),
            +b.armL.hand.rotation.x.toFixed(2), +b.armL.hand.rotation.y.toFixed(2), +b.armL.hand.rotation.z.toFixed(2),
            +b.armL.shoulder.rotation.y.toFixed(2) ],
    armR: [ +b.armR.shoulder.rotation.x.toFixed(2), +b.armR.shoulder.rotation.z.toFixed(2), +b.armR.elbow.rotation.x.toFixed(2) ],
    hipY: +b.hips.position.y.toFixed(3),
    legs: [ +b.legL.hip.rotation.x.toFixed(2), +b.legL.knee.rotation.x.toFixed(2), +b.legL.hip.rotation.z.toFixed(2),
            +b.legR.hip.rotation.x.toFixed(2), +b.legR.knee.rotation.x.toFixed(2), +b.legR.hip.rotation.z.toFixed(2) ],
  };
}"""


def capture(tag):
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 560}, device_scale_factor=1.5,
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

        metrics = {}
        for scn, cases in (('smash', SMASH_CASE), ('jumpsmash', JUMP_CASE)):
            vv = VIEWS_HI if scn == 'jumpsmash' else VIEWS
            metrics[scn] = {}
            for ph in PHASES:
                st = cases[ph]
                pg.evaluate("(o) => { window.__SR.poseLab(o, 70); }", st)
                metrics[scn][ph] = pg.evaluate(METRICS_JS)
                for v, js in vv.items():
                    pg.evaluate("() => { const S = window.__SR, P = S.state().p; %s S.render(); }" % js)
                    path = os.path.join(OUT, 'sm12815-%s-%s-%s-%s.png' % (tag, scn, ph, v))
                    pg.screenshot(path=path)
        b.close()
    with open(os.path.join(OUT, 'sm12815-%s-metrics.json' % tag), 'w') as f:
        json.dump(metrics, f, ensure_ascii=False, indent=1)
    print('captured', tag, 'errs', errs[:4])
    return metrics


GAME_JS = r"""() => {
  const S = window.__SR, b = S.body();
  S.input.move.x = 0; S.input.move.y = 0;
  S.setupRally({ shots: 3, px: 0, pz: -2.15 });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = 0; S.P.z = -2.15; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0;
  S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0; S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  for (let i = 0; i < 45; i++) S.tick(1 / 60);
  return S.state().phase;
}"""


def capture_game(tag, phase_p, out_name):
    """실제 게임 틱으로 스매시를 때리는 3인칭 화면을 captured p 시점에 찍습니다."""
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=game15' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.evaluate(GAME_JS)
        # 스매시 스윙 시작 → 실제 틱으로 진행하며 캡처 (p = t/dur)
        dur = pg.evaluate("""() => { const S = window.__SR, b = S.body(); b.swing('smash', {}); return b.swingState.dur; }""")
        shots = []
        for nm, pp in (('load', 0.30), ('drop', 0.42), ('hit', 0.62), ('follow', 0.74)):
            target = int(round(pp * dur * 60))
            pg.evaluate("""(n) => { const S = window.__SR; for (let i = 0; i < n; i++) S.tick(1 / 60); S.render(); }""", target if nm == 'load' else None)
            pg.evaluate("""(acc) => { const S = window.__SR; S.render(); }""", 0)
            path = os.path.join(OUT, '%s-game-%s.png' % (tag, nm))
            pg.screenshot(path=path)
            shots.append(path)
            if nm != 'follow':
                # 다음 페이즈까지의 추가 틱 수 계산용으로 현재 t 읽기
                pass
        b.close()
    print('game captured', shots)


def capture_game2(tag):
    """실제 게임 틱으로 스매시 스윙을 돌리며 4프레임 연속 캡처(3인칭 실제 화면)."""
    P.serve(PORT)
    with sync_playwright() as p:
        b = P.launch(p)
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.goto('http://127.0.0.1:%d/?test=1&nc=game15b' % PORT, wait_until='load')
        pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4); }")
        pg.evaluate(GAME_JS)
        pg.evaluate("() => { const S = window.__SR, b = S.body(); b.swing('smash', {}); }")
        marks = [0.30, 0.42, 0.62, 0.74]
        cur = 0.0
        for nm, pp in zip(PHASES, marks):
            pg.evaluate("""(p) => {
              const S = window.__SR, b = S.body();
              let guard = 0;
              while (b.swingState && (b.swingState.t / b.swingState.dur) < p && guard < 120) { S.tick(1 / 60); guard++; }
              S.render();
            }""", pp)
            path = os.path.join(OUT, '%s-game-%s.png' % (tag, nm))
            pg.screenshot(path=path)
        b.close()
    print('game captured', tag)


def label_bar(im, text, h=22):
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, im.width, h], fill=(12, 34, 26))
    dr.text((6, 5), text, fill=(232, 255, 220))
    return im


def compose():
    for scn, fname in (('smash', 'v12815-compare-smash.png'), ('jumpsmash', 'v12815-compare-jumpsmash.png')):
        cw, ch = 230, 330
        sheet = Image.new('RGB', (cw * 6, (ch + 22) * 4), (238, 242, 245))
        for r, ph in enumerate(PHASES):
            for ci, (tag, lab) in enumerate((('before', 'v1.28.14 BEFORE'), ('after', 'v1.28.15 AFTER'))):
                for vi, v in enumerate(('side', 'q34', 'front')):
                    f = os.path.join(OUT, 'sm12815-%s-%s-%s-%s.png' % (tag, scn, ph, v))
                    im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
                    x = (ci * 3 + vi) * cw
                    y = r * (ch + 22)
                    sheet.paste(im, (x, y + 22))
                    dr = ImageDraw.Draw(sheet)
                    dr.rectangle([x, y, x + cw, y + 22], fill=(12, 34, 26) if ci == 0 else (16, 62, 44))
                    dr.text((x + 5, y + 5), '%s  %s / %s' % (lab, scn, ph + ('' if vi else '  (side)')), fill=(230, 255, 215))
        path = os.path.join(OUT, fname)
        sheet.save(path)
        print('saved', path, sheet.size)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'after'
    if arg == 'compose':
        compose()
    elif arg == 'game':
        capture_game2(sys.argv[2] if len(sys.argv) > 2 else 'sm12815-before')
    else:
        capture(arg)
