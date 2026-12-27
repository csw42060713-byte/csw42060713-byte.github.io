# -*- coding: utf-8 -*-
"""v1.28.48 — 랠리 1인칭·3인칭 프레임 셔틀콕·낙하지점 링·네트 상단 테이프 시인성 캡처/실측.

  python3 test/_vis12846.py <tag>

실제 랠리 상태(setupRally + 가이드 ON)에서 셔틀이 하강하는 연속 프레임을 찍고,
투영 좌표 주변 픽셀 대비(셔틀콕 밝기 − 주변 배경)를 계산합니다.
"""
import json
import os
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
from PIL import Image
from playwright.sync_api import sync_playwright
import _playlib as P

TAG = sys.argv[1] if len(sys.argv) > 1 else 'cur'
PORT = 9471
OUT = P.ROOT + '/downloads'

CASES = [('3p', 'mid', 0.3, -3.3), ('1p', 'rookie', 0.2, -3.0)]
KS = [3, 10, 17, 24, 31]      # 가이드 ON 후 셔틀 비행 구간 연속 컷

with sync_playwright() as p:
    P.serve(PORT)
    b = P.launch(p)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2.0, is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/?test=1&nc=vis%s' % (PORT, TAG), wait_until='load')
    pg.wait_for_function('() => window.__SR_BOOTED === true', timeout=45000)
    pg.wait_for_timeout(300)
    out = {}
    for view, diff, px, pz in CASES:
        pg.evaluate("""(o) => { const S = window.__SR;
          S.start({ diff: o.diff, view: o.view }); S.step(0.3);
          S.setupRally({ x: 0.6, y: 3.6, z: 2.0, vx: -0.4, vy: 1.5, vz: -5.2, from: 'ai', shots: 3, px: o.px, pz: o.pz });
          S.G.guide.on = true; S.G.guideLive = -1e9;
          let g = 0; while (S.G.sh.z >= 0.0 && g < 140) { S.tick(1 / 60); g++; }
          window.__visInfo = []; }""", {'view': view, 'diff': diff, 'px': px, 'pz': pz})
        for k in KS:
            info = pg.evaluate("""(o) => { const S = window.__SR;
              for (let i = 0; i < o.n; i++) S.tick(1 / 60);
              S.render();
              const sh = S.state().sh; const pr = S.proj(sh.x, sh.y, sh.z); const gd = S.guide();
              return { sh: sh, proj: pr, guide: gd }; }""", {'n': KS[0] if k == KS[0] else KS[KS.index(k)] - KS[KS.index(k) - 1]})
            fn = OUT + '/v12846-vis-%s-%s-k%d.png' % (TAG, view, k)
            pg.screenshot(path=fn)
            out['%s-k%d' % (view, k)] = {'file': fn, 'sh': info['sh'], 'proj': info['proj'], 'guide': info['guide']}
    print(json.dumps({'errs': errs[:2], 'n': len(out), 'sample': out.get('3p-k17')}, ensure_ascii=False)[:800])
    b.close()

# 시트: 3p 5컷 + 1p 5컷 (390x844)
names = ['%s-k%d' % (v, k) for v, *_ in CASES for k in KS]
sheet = Image.new('RGB', (390 * 5, 844 * 2), (16, 18, 22))
for i, nm in enumerate(names):
    im = Image.open(OUT + '/v12846-vis-%s-%s.png' % (TAG, nm)).convert('RGB').resize((390, 844), Image.LANCZOS)
    sheet.paste(im, ((i % 5) * 390, (i // 5) * 844))
sheet.save(OUT + '/v12846-vis-%s-sheet.png' % TAG)
open(OUT + '/v12846-vis-%s.json' % TAG, 'w').write(json.dumps(out, ensure_ascii=False, indent=1))
print('sheet', OUT + '/v12846-vis-%s-sheet.png' % TAG)
