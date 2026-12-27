# -*- coding: utf-8 -*-
"""v1.28.47 — 득점→서브 재배치 순간 카메라 연속 프레임 캡처 + 회전각 실측 (before/after 비교).

  python3 test/_cam12847.py <tag> [view]

득점(POINT) 직후부터 서브 준비까지 60Hz 로 틱하며 매 2프레임 스크린샷 + 카메라 회전(°/f)·위치(m/f) 기록.
"""
import json
import math
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
import _playlib as P

TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
VIEW = sys.argv[2] if len(sys.argv) > 2 else '1p'
PORT = 9483
OUT = P.ROOT + '/downloads'

STEP = r"""() => {
  const S = window.__SR, G = S.G;
  S.tick(1 / 60);
  const c = S.camState();
  return { ph: G.phase, pos: c.pos.map(v => +v.toFixed(3)), quat: c.quat, look: c.look.map(v => +v.toFixed(3)), fov: +c.fov.toFixed(2),
           p: [+S.P.x.toFixed(2), +S.P.z.toFixed(2)] };
}"""


def qang(q1, q2):
    d = min(1.0, abs(sum(q1[i] * q2[i] for i in range(4))))
    return math.degrees(2 * math.acos(d))


with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.0, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=cam%s%s' % (PORT, TAG, VIEW), wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    pg.evaluate("""(v) => { const S = window.__SR, G = S.G;
      S.start({ diff: 'mid', view: v }); S.step(0.4);
      // 랠리 중 내가 뒤 코트에서 뛴 상황을 만든 뒤 득점
      G.phase = 'rally'; G.rallyShots = 5; G.lastHit = 'me';
      S.P.x = -1.2; S.P.z = -5.2; S.P.vx = 0; S.P.vz = 0; S.P.lunge = 0;
      for (let i = 0; i < 12; i++) S.tick(1 / 60);
      S.award('me', 'IN'); }""", VIEW)
    recs = []
    for i in range(150):
        r = pg.evaluate(STEP)
        recs.append(r)
        if i % 2 == 0 and i < 132:
            pg.screenshot(path=OUT + '/v12847-cam-%s-%s-f%02d.png' % (TAG, VIEW, i))
    rot = [round(qang(recs[i - 1]['quat'], recs[i]['quat']), 2) for i in range(1, len(recs))]
    pos = [round(math.dist(recs[i - 1]['pos'], recs[i]['pos']), 3) for i in range(1, len(recs))]
    # 서브 재배치 시점(phase == 'serve' 첫 프레임)
    i_serve = next((i for i, r in enumerate(recs) if r['ph'] == 'serve'), -1)
    out = {'tag': TAG, 'view': VIEW, 'i_serve': i_serve,
           'trace': [{'i': i, 'ph': r['ph'], 'pos': r['pos'], 'look': r['look'], 'p': r['p'], 'rot': (rot[i - 1] if i > 0 else 0), 'posd': (pos[i - 1] if i > 0 else 0)} for i, r in enumerate(recs[:110])], 'rot_max': max(rot), 'rot_i': rot.index(max(rot)) + 1,
           'rot_after_serve': rot[i_serve:i_serve + 14] if i_serve >= 0 else [], 'pos_after_serve': pos[i_serve:i_serve + 14] if i_serve >= 0 else [],
           'rot_around': rot[max(0, i_serve - 4):i_serve + 16] if i_serve >= 0 else [], 'errs': errs[:2]}
    print(json.dumps(out, ensure_ascii=False))
    open(OUT + '/v12847-cam-%s-%s.json' % (TAG, VIEW), 'w').write(json.dumps(out, ensure_ascii=False, indent=1))
    b.close()

# 시트: 서브 전환 앞 4프레임 ~ 서브 후 14프레임
i0 = max(0, (out['i_serve'] - 4) // 2 * 2)
cols = 8
idx = [k for k in range(i0, min(130, i0 + 32), 2)]
sheet = Image.new('RGB', (195 * cols, 422 * ((len(idx) + cols - 1) // cols)), (16, 18, 22))
d = ImageDraw.Draw(sheet)
for n, k in enumerate(idx):
    pth = OUT + '/v12847-cam-%s-%s-f%02d.png' % (TAG, VIEW, k)
    try:
        im = Image.open(pth).convert('RGB').resize((195, 422), Image.LANCZOS)
    except Exception:
        continue
    r, c = divmod(n, cols)
    sheet.paste(im, (c * 195, r * 422))
    d.text((c * 195 + 3, r * 422 + 3), 'f%02d %s' % (k, recs[k]['ph'] if k < len(recs) else ''), fill=(255, 230, 90))
sheet.save(OUT + '/v12847-cam-%s-%s-sheet.png' % (TAG, VIEW))
print('sheet', OUT + '/v12847-cam-%s-%s-sheet.png' % (TAG, VIEW))
