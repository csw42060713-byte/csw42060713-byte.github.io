"""v1.28.29 — 남은 구질/상황의 실제 3인칭 게임 카메라 연속 5컷 캡처.

  드라이브 · 헤어핀 · 언더클리어 · 백핸드 클리어/드롭/스매시 · 서브→리시브 · 사이드 샤세 수비

  python3 test/_seq12829.py <tag> [sheet_name]
"""
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

PORT = 9394
OUT = P.ROOT + '/downloads'
TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
SHEET = sys.argv[2] if len(sys.argv) > 2 else ('seq12829-%s.png' % TAG)
CUTS = [0.14, 0.32, 0.50, 0.66, 0.82]

SETUP = r"""(o) => {
  const S = window.__SR, b = S.body();
  S.setupRally({ shots: 3, px: o.x, pz: o.z });
  S.G.phase = 'rally'; S.G.sh.serveHold = true; S.G.lastHit = 'ai';
  S.P.x = o.x; S.P.z = o.z; S.P.vx = 0; S.P.vz = 0; S.P.vy = 0;
  S.P.stepT = 0; S.P.stepHold = 0; S.P.lunge = 0; S.P.stepKind = ''; S.P.lungeHold = 0;
  S.P.recoverT = 0; S.P.bodyJump = 0; S.P.air = false; S.P.jy = 0; S.P.jvy = 0; S.P.jumpCd = 0; S.P.jumpWind = 0; S.P.land = 0;
  S.P.stamina = 100;
  b.ik.last = ''; b.ik.init = false; b.ik.dirX = 0; b.ik.dirZ = 0; b.ik.w = 0;
  S.input.move.x = 0; S.input.move.y = 0;
  for (let i = 0; i < 40; i++) S.tick(1 / 60);
  if (o.type) b.swing(o.type, o.bh ? { backhand: true } : {});
}"""

ADV = r"""(p) => {
  const S = window.__SR, b = S.body();
  let guard = 0;
  while (b.swingState && (b.swingState.t / b.swingState.dur) < p && guard < 150) { S.tick(1 / 60); guard++; }
  S.render();
  return +(b.swingState ? (b.swingState.t / b.swingState.dur) : -1).toFixed(2);
}"""

SWINGS = [
    ('drive', dict(x=0.0, z=-1.2, type='drive')),
    ('hairpin', dict(x=0.0, z=1.5, type='hairpin')),
    ('under', dict(x=0.0, z=-1.5, type='under')),
    ('bhClear', dict(x=-0.7, z=-1.5, type='clear', bh=True)),
    ('bhDrop', dict(x=-0.7, z=-1.0, type='drop', bh=True)),
    ('bhSmash', dict(x=-0.7, z=-1.5, type='smash', bh=True)),
]

# 화면에서 선수가 차지하는 중앙 영역만 잘라 시트로
CROP = (100, 415, 290, 665)   # CSS px (390x844 기준) → (x0,y0,x1,y1)

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    DSF = 2.0
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=DSF,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=sq%s' % (PORT, TAG), wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = window.__SR; S.start({ diff: 'mid', view: '3p' }); S.step(0.4);"
                " document.querySelectorAll('.hud,#hud,.top-actions,.scoreboard,.vitals,#stick,#swipe-trail-canvas,.toast,#toast').forEach(e=>{ if(e) e.style.display='none'; }); }")
    for name, o in SWINGS:
        pg.evaluate(SETUP, o)
        for i, pp in enumerate(CUTS):
            pr = pg.evaluate(ADV, pp)
            pg.screenshot(path=os.path.join(OUT, 'sq12829-%s-%s-%d.png' % (TAG, name, i)))
    # 서브→리시브: poseLab 으로 서브 자세·리시브 자세를 고정한 뒤 게임 카메라 그대로 캡처
    for nm, st in (('serve', dict(ready=1, crouch=0.22, serveHold=1)), ('recv', dict(ready=1, crouch=0.30, recv=1))):
        pg.evaluate(SETUP, dict(x=0.0, z=-1.6, type=None))
        pg.evaluate("(o) => { const S = window.__SR; S.poseLab(o, 60); S.render(); }", st)
        pg.screenshot(path=os.path.join(OUT, 'sq12829-%s-%s-0.png' % (TAG, nm)))
    # 사이드 샤세 수비: 실제 이동 입력으로 오른쪽→왼쪽 연속 5컷
    for nm, mv, z in (('chasseR', 1, -1.2), ('chasseL', -1, -1.2)):
        pg.evaluate(SETUP, dict(x=0.0, z=z, type=None))
        pg.evaluate("(mv) => { window.__SR.input.move.x = mv; }", mv)
        for i in range(5):
            pg.evaluate("() => { const S = window.__SR; for (let k = 0; k < 5; k++) S.tick(1/60); S.render(); }")
            pg.screenshot(path=os.path.join(OUT, 'sq12829-%s-%s-%d.png' % (TAG, nm, i)))
        pg.evaluate("() => { window.__SR.input.move.x = 0; }")
    print('captured errs', errs[:3])
    b.close()

ROWS = [s[0] for s in SWINGS] + ['serve', 'recv', 'chasseR', 'chasseL']
bx = [int(v * 2.0) for v in CROP]
cw = bx[2] - bx[0]
ch = bx[3] - bx[1]
sheet = Image.new('RGB', (cw * 5, (ch + 16) * len(ROWS)), (18, 20, 24))
d = ImageDraw.Draw(sheet)
for r, nm in enumerate(ROWS):
    y0 = r * (ch + 16)
    d.text((4, y0 + 2), '%s  %s' % (nm, TAG), fill=(255, 220, 90))
    for i in range(5):
        pth = os.path.join(OUT, 'sq12829-%s-%s-%d.png' % (TAG, nm, i))
        if os.path.exists(pth):
            im = Image.open(pth).convert('RGB').crop(bx)
            sheet.paste(im, (i * cw, y0 + 16))
sheet.save(os.path.join(OUT, SHEET))
print('sheet', os.path.join(OUT, SHEET), sheet.size)
# 2행씩 반으로 잘라 보기 좋게
half = (ch + 16) * 3
for k in range(2):
    sheet.crop((0, k * half, sheet.width, min(sheet.height, (k + 1) * half) if k == 0 else sheet.height)).save(os.path.join(OUT, SHEET.replace('.png', '-%s.png' % 'ab'[k])))
