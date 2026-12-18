"""v1.28.3 — 코발트 세트(코발트 카본 프레임 · 코발트 타월 그립 · 코발트 크레스트 스텐실) 캡처

  · 셔틀릭스에서 코발트 라켓을 입고 오는 길(?c=)로 게임에 들어가, 코발트 부품이
    기본 파츠로 떨어지지 않고 3D 라켓에 그대로 그려지는지 눈으로 확인합니다.
  실행: python3 test/_cobalt1283.py
"""
import base64
import json
import sys

sys.path.insert(0, '/workspace/work/badminton-rally-3d/badminton-rally-3d/test')
import _playlib as P

ROOT = P.ROOT
OUT = ROOT + '/downloads'

cfg = {
    'body': 'power77', 'frame': 'cobalt_carbon', 'string': 'cobalt', 'grip': 'cobalt_towel',
    'stencil': 'cobalt_crest', 'charm': 'none', 'effect': 'none', 'initial': 'SW',
}
code = base64.b64encode(json.dumps(cfg).encode()).decode().replace('+', '-').replace('/', '_').replace('=', '')
PORT = 9381
P.serve(PORT)
errs = []
with P.sync_playwright() as p:
    b = P.launch(p)
    pg = P.page(b, 'http://127.0.0.1:%d/?c=%s&test=1&nc=cobalt1283' % (PORT, code), w=390, h=844, errs=errs)

    applied = pg.evaluate("() => ({ racket: window.__SR.save.racket, imported: window.__SR.save.imported })")
    print('applied', json.dumps(applied, ensure_ascii=False), flush=True)

    # 1) 셔틀릭스 스킨 탭 — '가져온' 상태와 착용 파츠 이름
    pg.evaluate("() => window.__SR.ui && window.__SR.ui.openShop ? window.__SR.ui.openShop('import') : null")
    pg.wait_for_timeout(700)
    pg.screenshot(path=OUT + '/v1283-cobalt-import.png')

    # 2) 인게임 3D 라켓 — 코발트 프레임·그립·헤드 마크
    pg.evaluate("() => { window.__SR.ui.closeShop(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => window.__SR.start({ diff: 'mid', mode: 'single', style: 'balanced' })")
    pg.wait_for_timeout(2600)
    pg.screenshot(path=OUT + '/v1283-cobalt-ingame.png')

    # 3) 헤드 클로즈업 (검증용 고정 카메라가 있으면 그 자리에서)
    pg.evaluate("() => { if (window.__SR_FREECAM) window.__SR_FREECAM(true); }")
    pg.wait_for_timeout(200)
    head = pg.evaluate("() => window.__SR.head()")
    print('head', json.dumps(head), flush=True)
    pg.screenshot(path=OUT + '/v1283-cobalt-ingame-2.png')

    # 4) 결과 카드(2D) — drawRacket 한 벌이 같은 코발트 크레스트를 그리는지
    card = pg.evaluate("""async () => {
      const mod = await import('./js/card.js?v=1.28.3');
      const cv = document.createElement('canvas');
      cv.id = 'cobalt-card'; cv.width = 840; cv.height = 1200;
      cv.style.cssText = 'position:fixed;left:0;top:0;width:420px;height:600px;z-index:99999;background:#0b1a16';
      document.body.appendChild(cv);
      mod.drawRacket(cv, window.__SR.save.racket, { w: 420, h: 600 });
      return true;
    }""")
    print('card hook', card, flush=True)
    pg.wait_for_timeout(400)
    if card:
        pg.locator('#cobalt-card').screenshot(path=OUT + '/v1283-cobalt-card.png')

    b.close()
print('errors', json.dumps(errs[:6], ensure_ascii=False))
